+++
title = "RunWise"
description = "Cross-platform 5K/10K adaptive running coach sharing one pure TypeScript engine across an Expo mobile app, web PWA, and SwiftUI watchOS companion — backed by Supabase RLS and native/web billing."
status = "Active"
stage = "Pre-launch"
category = "Product"
year = "2026"
last_synced = "2027-01-02"
visibility = "private"
featured = true
weight = 2
case_study = "/blog/runwise-engineering-case-study/"
milestone = "iOS App Store submission (StoreKit 2), live Razorpay swap & Apple Watch field test"
proof = "1 pure TS core across 3 clients; RLS + DB triggers; StoreKit 2, Play Billing & Razorpay Edge Functions."
tech = ["TypeScript", "Expo / React Native", "SwiftUI watchOS", "React + Vite", "Supabase / PostgreSQL RLS", "StoreKit 2 / Play Billing", "Razorpay UPI", "HealthKit", "PostHog"]
live_url = "https://runwise.co.in"
+++

{{< arch_callout title="Private Repo · Shipped Architecture Snapshot" subtitle="Verified against runwise-platform (Jan 2027)" >}}
Source repositories are kept private while preparing store submission — here is the verified system boundary and what is already shipped:

```text {linenos=false}
  ┌─────────────────────┐  ┌─────────────────────┐  ┌───────────────────────┐
  │  mobile/ (Primary)  │  │  web/ (Maint. mode) │  │  watch/ (SwiftUI)     │
  │  Expo React Native  │  │  app.runwise.co.in  │  │  HKWorkoutSession     │
  │  SecureStore auth   │  │  Vite PWA + Leaflet │  │  WatchConnectivity    │
  └──────────┬──────────┘  └──────────┬──────────┘  └──────────┬────────────┘
             │                        │                        │
             └──────────────┬─────────┴───────────┬────────────┘
                            ▼                     ▼
                ┌──────────────────────┐  ┌──────────────────────────┐
                │ api/src/ (Pure TS)   │  │ Supabase + Edge Functions│
                │ planGenerator        │  │ Postgres RLS + triggers  │
                │ workoutStateMachine  │  │ ops schema + admin tools │
                │ gpsMetrics, payments │  │ Apple / Google IAP verify│
                └──────────────────────┘  │ Razorpay webhook HMAC    │
                                          └──────────────────────────┘
```

- **Shipped backend & billing:** Server-verified **StoreKit 2 (iOS)** & **Google Play Billing (Android)** Edge Functions + migration `019_native_iap.sql`, plus Razorpay Checkout.js & webhook (Test Mode live; Live KYC under review).
- **Hardened data & auth boundaries:** PostgreSQL RLS, DB triggers syncing `user_profiles.email` from `auth.users` (dropping client writes), `ops` schema & admin helpers, and chunked `expo-secure-store` tokens on mobile.
- **Automated verification:** `node --test` pure-TS domain suite, standalone Swift math tests, mobile `tsc --noEmit`, Vite prod build, and headless Chromium E2E tests.
{{< /arch_callout >}}

## Overview

RunWise (`runwise.co.in`) is an adaptive 5K/10K running coach built across a **primary Expo / React Native** mobile app (`mobile/`), a **standalone SwiftUI watchOS** companion (`watch/`), and a **web PWA** (`web/` at `app.runwise.co.in`) — all sharing one pure TypeScript domain engine (`api/src/`).

→ **Read the full engineering breakdown:** [Building RunWise: Engineering a Cross-Platform Running Coach with One Core Engine](/blog/runwise-engineering-case-study/)

## Why I Built It

Beginner and returning runners rarely stick to static PDFs or generic pace calculators, while rewriting workout rules, timers, and GPS math separately across web, mobile, and watch introduces subtle pacing bugs. I wanted one deterministic coaching core with local-first offline execution and zero-friction guest onboarding.

## Key Engineering Highlights

- **Shared pure TypeScript core (`api/src/`):** Periodized plan generation, pace zones, wall-clock-safe workout state machine (`syncWorkoutToNow`), GPS drift/spike filtering, payment helpers, and idempotent guest-to-cloud migration.
- **Channel-aware monetization (web + native stores):** Razorpay Checkout.js + HMAC-SHA256 webhooks for web (`app.runwise.co.in`), alongside store-compliant **StoreKit 2 (iOS)** and **Google Play Billing (Android)** IAP flows with server-side Supabase verification and anti-steering pricing separation.
- **Standalone watchOS companion (`watch/`):** `HKWorkoutSession`, `HKLiveWorkoutBuilder`, `HKWorkoutRouteBuilder`, `.duckOthers` voice coaching, live HR zones, MapKit route view, and `WatchConnectivity` sync via `WatchBridge`.
- **Database integrity & security hardening:** Supabase PostgreSQL with Row-Level Security, auth-to-profile email sync triggers (preventing client spoofing), an isolated `ops` schema with test-user flags/admin helpers, chunked `expo-secure-store` auth storage on mobile, and CSP Report-Only on web.
- **Cross-platform identity & zero-cost maps:** Google profile photo sync across mobile, web, and watch; Leaflet + Esri/OpenStreetMap route maps with zero map API billing.

## Pragmatic Scope Decisions & Current Status

- **Web/PWA intentionally in maintenance mode:** Feature investment moved off mobile browsers (due to OS background audio/GPS throttling) — web serves initial signups, plan preview, and Razorpay checkout, while native apps own core running sessions.
- **Current next steps:** Completing App Store Connect IAP setup for iOS submission, swapping Razorpay Test → Live once KYC approval completes, outdoor Apple Watch field-testing (`watch/` scope frozen), and then Android Play Store submission.
- *(Source repositories kept private — happy to screen-share a live architecture walkthrough.)*
