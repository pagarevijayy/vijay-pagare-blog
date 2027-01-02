+++
title = "RunWise"
description = "Cross-platform 5K/10K adaptive running coach sharing one pure TypeScript engine across a mobile-first web PWA, Expo mobile app, and SwiftUI watchOS companion."
status = "Active"
stage = "Private beta"
category = "Product"
year = "2026"
last_synced = "2027-01-02"
visibility = "private"
featured = true
weight = 2
case_study = "/blog/runwise-engineering-case-study/"
milestone = "Physical Apple Watch field testing, outdoor locked-screen runs & live Razorpay activation"
proof = "One pure TS engine shared across web PWA, Expo mobile & SwiftUI watchOS."
tech = ["TypeScript", "Expo / React Native", "React + Vite", "SwiftUI watchOS", "HealthKit", "Supabase", "PostgreSQL RLS", "Razorpay UPI", "PostHog"]
live_url = "https://runwise.co.in"
+++

## Overview

RunWise (`runwise.co.in`) is an adaptive 5K/10K running coach built across a **mobile-first Live Run Coach PWA** (`web/`), an **Expo / React Native** mobile app (`mobile/`), and a standalone **SwiftUI watchOS** companion (`watch/`) — all sharing one pure TypeScript domain engine (`api/src/`).

→ **Read the full engineering breakdown:** [Building RunWise: Engineering a Cross-Platform Running Coach with One Core Engine](/blog/runwise-engineering-case-study/)

## Why I Built It

Beginner and returning runners rarely stick to static PDFs or generic pace calculators, while rewriting workout rules, timers, and GPS math separately across web, mobile, and watch introduces subtle pacing bugs. I wanted one deterministic coaching core with local-first offline execution and zero-friction onboarding.

## Key Engineering Highlights

- **Shared pure TypeScript core (`api/src/`):** Periodized plan generation, pace zones, wall-clock-safe workout state machine, GPS drift/spike filtering, and idempotent guest-to-cloud migration.
- **Standalone watchOS companion (`watch/`):** `HKWorkoutSession`, `HKLiveWorkoutBuilder`, `HKWorkoutRouteBuilder`, `.duckOthers` voice coaching, live HR zones, MapKit route view, and `WatchConnectivity` sync via `WatchBridge`.
- **Local-first offline sync & RLS:** Workouts save locally with no login wall and merge idempotently into Supabase PostgreSQL (protected by Row-Level Security) on sign-in.
- **Feature-flagged UPI checkout:** Interchangeable `MockUpiAdapter` and Razorpay Supabase Edge Functions with HMAC-SHA256 signature verification.
- **Zero-cost maps & automated QA:** Leaflet + Esri/OpenStreetMap route maps, `node --test` domain tests, standalone Swift math tests, and headless Chromium E2E verification.

## Current Status

Landing page live at `runwise.co.in` with early-access capture and PostHog telemetry. Core web PWA, mobile app, backend, and watchOS simulator builds are verified by automated tests; outdoor locked-screen runs, physical Apple Watch field testing, and live Razorpay activation are next. *(Source repositories kept private — happy to screen-share a walkthrough.)*
