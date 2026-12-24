+++
title = "Building RunWise: Engineering a Cross-Platform Running Coach with One Core Engine"
date = "2026-12-25T00:30:00+05:30"
description = "An engineering case study on sharing pure domain logic across web PWA, Expo mobile, and watchOS, handling lock-screen timers, filtering noisy GPS, offline-first sync, and testing without overbuilding."
tags = ["engineering", "architecture", "caseStudy"]
slug = "runwise-engineering-case-study"
featured = true
+++

> Note: Co-written with AI • Edited by Vijay

Most side projects stop at a nice UI. What actually makes a consumer app hard is everything that happens once someone locks their phone and steps outside: timers drift, GPS jumps across streets, audio cues cut off music, workouts fail to sync on patchy cellular data, and payment keys shouldn't be live before you're ready to charge.

[RunWise](https://runwise.co.in) (`runwise-platform`, private repo) is an adaptive 5K/10K running coach built across four surfaces:

- **Mobile-first Live Run Coach PWA** (`web/` — Vite, React, TypeScript)
- **iOS & Android app** (`mobile/` — Expo / React Native, TypeScript)
- **Standalone Apple Watch companion** (`watch/` — SwiftUI, watchOS 10+, HealthKit, WatchConnectivity)
- **Backend & payments** (`api/supabase/` — Supabase Auth, PostgreSQL with RLS, Deno Edge Functions)

Because the product is commercial, the main repository stays private. This write-up walks through the architecture, the concrete engineering problems solved, the trade-offs I made, and what is still left to validate on physical hardware.

*(If you're a hiring manager and want a live walkthrough of the codebase or test suite, reach out on [LinkedIn / email](/collaborate/) — happy to screen-share.)*

---

## 1. Architecture: One Pure Domain Core, Thin Clients

The core constraint was simple: **don't rewrite workout rules, pace calculations, or migration logic three times across web, mobile, and tests.**

```text
runwise-platform/
├── api/
│   ├── src/                   # Pure TypeScript domain engine (zero UI/platform deps)
│   │   ├── planGenerator.ts   # Periodized plans, today-or-later scheduling, effort adaptation
│   │   ├── paceZones.ts       # Target pace zone math
│   │   ├── workoutStateMachine.ts # Wall-clock-safe interval state machine
│   │   ├── gpsMetrics.ts      # Drift/spike filtering, rolling pace, splits, downsampling
│   │   ├── migration.ts       # Idempotent guest → cloud merge & cleanup rules
│   │   ├── payments.ts        # Feature-flagged paywall & adapter interface
│   │   └── watchContract.ts   # Typed payload contract between phone & watchOS
│   └── supabase/              # Postgres migrations (RLS) + Deno Edge Functions
├── web/                       # Live Run Coach PWA (localStorage, Leaflet/OSM, Web Audio)
├── mobile/                    # Expo React Native app (AsyncStorage, WatchBridge)
├── watch/                     # SwiftUI watchOS app (HKWorkoutSession, MapKit, AVSpeech)
└── tests/                     # node --test (API), Swift unit tests, headless Chromium E2E
```

A few deliberate choices here:

- **Zero-dependency core (`api/src/`):** Runs identically inside Vite, Expo, and Node's built-in test runner (`node --test`). No framework glue, no mock server needed to test core logic.
- **Explicit Swift parity for watchOS:** watchOS can't import TypeScript directly, so pure Foundation math lives in `watch/WatchWorkoutMath.swift` — mirroring the same constants and rules as `api/src/gpsMetrics.ts` and tested independently with `swiftc` (no simulator required for unit tests).
- **Zero-cost maps:** The web PWA uses open-source **Leaflet + Esri/OpenStreetMap** tiles and mobile uses lightweight SVG route previews — zero map API keys or per-load billing.

---

## 2. Wall-Clock-Safe Workout State Machine

A classic bug in browser and mobile workout timers is trusting `setInterval(..., 1000)`. The moment a runner locks their phone or switches to Spotify, the OS throttles or pauses JS timers. A 3-minute run interval quietly turns into 4 minutes and 20 seconds.

In `api/src/workoutStateMachine.ts`, workout progression is modeled as a pure state transition driven by **wall-clock timestamps** (`lastUpdatedMs`):

```ts
export function syncWorkoutToNow(
  state: WorkoutTimerState,
  workout: Workout,
  nowMs = Date.now()
): TickResult {
  if (state.status !== 'running') {
    return { state, stepChanged: false, completed: state.status === 'completed' }
  }
  const anchor = state.lastUpdatedMs ?? nowMs
  const elapsedSeconds = Math.floor((nowMs - anchor) / 1000)
  if (elapsedSeconds <= 0) {
    return { state, stepChanged: false, completed: false }
  }
  const result = tickWorkoutState(state, workout, elapsedSeconds)
  return {
    ...result,
    state: {
      ...result.state,
      lastUpdatedMs: anchor + elapsedSeconds * 1000,
    },
  }
}
```

Two details make this reliable:

1. **Multi-step catch-up:** `tickWorkoutState()` loops with `while (remaining <= 0)`, so if a user backgrounds the app for 6 minutes and crosses two interval transitions, it lands on the exact right step and remaining seconds (or marks the workout `completed`).
2. **Sub-second remainder preservation:** Notice `lastUpdatedMs: anchor + elapsedSeconds * 1000` instead of `nowMs`. That prevents losing fractional seconds on every tick and drifting behind over a 45-minute run.

---

## 3. Filtering Noisy GPS (Drift & Spikes)

Raw mobile and watch GPS is messy. Sitting still indoors produces phantom 5–10 m jumps ("drift"), while brief signal reflections jump a runner 200 m down the road in one second ("spikes").

Instead of pulling in a heavy Kalman filter upfront, both `api/src/gpsMetrics.ts` and `watch/WatchWorkoutMath.swift` use a **three-gate greedy filter** with identical thresholds:

1. **Accuracy gate (`<= 35 m`):** Drops coarse cell-tower or indoor fixes whose reported horizontal accuracy is worse than 35 meters. On watchOS, it also rejects negative `horizontalAccuracy` values (CoreLocation's sentinel for an invalid fix).
2. **Minimum movement gate (`>= 3 m`):** Uses great-circle distance (Haversine in TypeScript, `CLLocation.distance(from:)` in Swift) and ignores fixes less than 3 meters from the *last accepted* point. Because `lastSample` isn't updated when a fix is dropped, slow walking still accumulates naturally until the runner genuinely moves 3 meters — while standing still adds zero phantom distance.
3. **Max speed gate (`<= 10 m/s` / 36 km/h):** Rejects physically impossible "teleport" spikes between fixes (10 m/s is roughly peak world-record sprint pace).

On top of the raw fix filter, the TypeScript engine handles two more practical issues:

- **Rolling 30-second pace window:** Instantaneous GPS pace swings wildly between fixes. `computeRollingPaceSecPerKm()` computes pace over the last 30 seconds of accepted points (requiring at least 25 m and 5 s of window data) so live pace guidance stays readable.
- **Route downsampling (`max 300 points`):** Caps stored route polylines evenly while preserving the start and end points so `localStorage`, `AsyncStorage`, and Postgres JSONB payloads stay small.

**Known trade-off:** It's a stateless heuristic, not a curve-smoothing filter. A moderately bad fix (e.g., 25 m accuracy jumping at 8 m/s) can still slip through, and real-world urban-canyon tuning depends on outdoor test runs — not synthetic unit tests.

---

## 4. Local-First With Idempotent Guest → Cloud Migration

Beginner runners drop off fast when hit with a sign-up wall before their first workout. So RunWise lets runners start and finish workouts **offline or signed out** (`localStorage` on web, `AsyncStorage` guest bucket on mobile).

The tricky part happens later when they finally sign in: you must merge local history without duplicating runs, overwriting an existing cloud profile, or silently losing data if a network call drops mid-sync.

`api/src/migration.ts` isolates that merge into pure, testable functions:

- **Never overwrite an existing cloud profile** with guest onboarding data (`shouldUploadProfile = !hasCloudProfile && hasGuestProfile`).
- **Deduplicate runs by `completedAt` timestamp** across cloud and local lists so re-running migration is idempotent.
- **Preserve cloud workout overrides** when both sides edited the same `workoutId`.
- **Two-phase bucket cleanup:** `shouldClearGuestBucket(hasRemoteClient, allRunsSynced)` returns `true` only when a remote client exists *and* every pending upload succeeded. If even one insert fails offline, the local guest bucket stays intact.

On the backend, every user-owned table (`profiles`, `plans`, `workout_overrides`, `progress_logs`, `payment_orders`, `entitlements`) is protected by **PostgreSQL Row-Level Security (RLS)** scoped to `auth.uid() = user_id`.

---

## 5. Native Apple Watch Companion (`watch/`)

Running with a phone isn't ideal, so the watchOS companion runs **standalone** rather than acting as a thin mirror:

- **Workout & background lifecycle:** `HKWorkoutSession` + `HKLiveWorkoutBuilder` with `workout-processing` background mode, plus `HKWorkoutRouteBuilder` to write GPS routes back to Apple Health.
- **Audio coexistence:** `WatchAudioCoach.swift` configures `AVAudioSession` with `.playback`, `.voicePrompt`, and `[.duckOthers, .interruptSpokenAudioAndMixWithOthers]`, speaks concise `10s` lead-in and `3-2-1` cues via `AVSpeechSynthesizer`, and **deactivates with `.notifyOthersOnDeactivation`** on a short `0.35s` debounce after speaking finishes so background music/podcasts smoothly fade back up.
- **HealthKit distance priority:** On watchOS, `handleLocations()` keeps GPS-accumulated distance strictly as a fallback when HealthKit isn't already reporting calibrated distance (`!hkReportedDistance`), avoiding double-counting or noisier overwrites.
- **Phone sync:** `WatchSessionManager` syncs completed workout metrics and routes back to iOS over `WatchConnectivity` via a typed `WatchBridge` contract (`api/src/watchContract.ts`).

---

## 6. Feature-Flagged UPI Monetization

Monetization is wired end-to-end without forcing payments live on day one:

- `isWorkoutPaywalled()` in `api/src/payments.ts` always returns `false` while `feature_flags.payments.enabled` is `false`.
- Client checkout swaps cleanly between `MockUpiAdapter` and live Razorpay Supabase Edge Functions without redeploys.
- `payments-create-order` authenticates the caller's Supabase JWT, checks the server-side `feature_flags` row, creates the INR order with Razorpay's API using server-only secrets, and records it in `payment_orders`.
- `payments-verify` recomputes the **HMAC-SHA256** signature (`${orderId}|${paymentId}`) with Web Crypto against `RAZORPAY_KEY_SECRET` before marking the order `paid` and upserting `entitlements`.

---

## 7. Spec-Driven Development & Verification

I built RunWise heavily using AI coding agents. The lesson that mattered most wasn't prompting — it was **treating specs, pure modules, and automated tests as the real guardrails** so fast generation didn't turn into silent regressions across three platforms:

- **Single spec source of truth:** `SPEC.md`, `docs/design-tokens.md`, `docs/architecture.md`, and `docs/screens/*.md` keep mobile, web, and watch aligned.
- **Deterministic API & domain tests (`node --test tests/api/*.test.ts`):** Covers plan generation, today-or-later scheduling, pace zones, wall-clock catch-up, GPS filtering, idempotent migration, watch contract payloads, and payment gating.
- **Standalone Swift math tests (`swiftc`):** Runs `tests/watch/run_watch_tests.swift` directly against `watch/WatchWorkoutMath.swift`.
- **Headless Chromium E2E (`tests/e2e/verify-web.mjs`):** Exercises the built mobile-first web PWA automatically via CDP.
- **Type checks & builds:** `tsc --noEmit` on mobile, `tsc -b && vite build` on web, and `xcodebuild` targeting `watchOS Simulator`.

---

## 8. Honest Current Status & What's Next

Shipping software cleanly means being clear about what is done versus what still needs real-world validation:

- **Done & verified in code/tests/simulators:** Shared TypeScript engine, web PWA build + E2E suite, Expo TypeScript app, Supabase schema/RLS + Edge Functions, watchOS UI + `WatchWorkoutMath` tests + simulator build.
- **Still pending before broad launch:**
  - Live deployment of the web PWA at `app.runwise.co.in`
  - Three outdoor locked-screen validation runs (to stress-test audio ducking, background timer recovery, and GPS thresholds in real conditions)
  - Physical Apple Watch hardware field test (HealthKit provisioning refresh, haptics, `HKWorkoutRouteBuilder` writeback, and paired `WatchConnectivity` sync)
  - External App Store / Play Store builds (`eas build` / TestFlight) and live Razorpay keys once payments are flipped on

The biggest takeaway from building this way: in an agentic workflow, generating features is cheap. What separates a reliable product from a demo is designing clean boundaries (`api/src/`), isolating risky side effects (RLS, HMAC verification, two-phase guest cleanup), catching edge cases before users hit them (wall-clock timers, GPS spikes, audio ducking), and keeping verification honest.

---

*Want to see the product overview? Check the [RunWise project page](/projects/runwise/) or visit [runwise.co.in](https://runwise.co.in).*
