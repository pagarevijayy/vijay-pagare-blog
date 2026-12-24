+++
title = "RunWise"
description = "Full-stack adaptive 5K/10K running coach (Expo RN, Vite PWA, SwiftUI watchOS, shared TS engine, Supabase RLS & UPI payments)."
status = "Active"
category = "Product"
year = "2026"
featured = true
weight = 2
tech = ["TypeScript", "Expo / React Native", "React + Vite SSR", "SwiftUI watchOS", "Supabase", "PostgreSQL RLS", "PostHog"]
live_url = "https://runwise.co.in"
github_url = "https://github.com/pagarevijayy/runwise-platform"
+++

## Overview

RunWise (`runwise.co.in`) is a cross-platform 5K/10K adaptive running coach platform combining **Expo / React Native** mobile apps, a **React + Vite SSR** web builder and landing platform, and **SwiftUI watchOS** wrist-guided workouts—all powered by one shared pure TypeScript coaching engine.

## Why I Built It

Beginner and returning runners rarely stick to static PDFs or generic pace calculators, while building separate plan-generation logic across web, mobile, and watch targets creates subtle pacing bugs. I wanted a single deterministic coaching core paired with a fast, instrumentation-backed web funnel (`runwise.co.in`).

## What I Was Exploring

- Sharing **one pure TypeScript domain engine**—periodized plan generation, pace zones, wall-clock-safe workout state machine, and spike-filtered GPS metrics—across Expo/React Native, React + Vite SSR web builder, and SwiftUI watchOS targets.
- Custom **Vite SSR static prerendering** (`src/entry-server.jsx` → `dist/index.html`) for instant first paint and full SEO crawlability without adopting a heavier meta-framework.
- Feature-flagged **Razorpay UPI checkout** and waitlist capture backed by **Supabase PostgreSQL Row-Level Security (RLS)** and **Edge Functions**, paired with **PostHog** funnel telemetry.

## How It Works

A shared pure TypeScript engine computes periodized training blocks, adaptive pace zones, and wall-clock-safe workout transitions without clock-drift bugs. On the web, a custom build pipeline compiles client and SSR bundles (`vite build` + `vite build --ssr`), prerenders static HTML alongside `sitemap.xml`, `robots.txt`, and Schema.org/OG metadata, and persists structured signups and feature-flagged Razorpay UPI checkout state via Supabase Edge Functions and PostgreSQL RLS policies.

## Interesting Problems

- **Wall-Clock-Safe Workout State & GPS Filtering:** Ensuring interval timers stay accurate across backgrounding/sleep transitions while smoothing noisy GPS distance/pace spikes on device.
- **Zero-Framework SSR SEO:** Achieving static-HTML speed, rich Schema.org metadata, and clean hydration on a lightweight React + Vite stack.
- **Secure Client Submissions & Checkout:** Locking down Supabase Postgres tables with strict RLS policies and handling payment verification inside Edge Functions.

## Current Status

Live platform and web coach PWA at `runwise.co.in` (`app.runwise.co.in`) with PostHog funnel telemetry, Supabase Edge Functions + PostgreSQL RLS, idempotent guest-to-cloud migration, zero-key Leaflet + OpenStreetMap route maps, and cross-platform coaching clients. Open source at [pagarevijayy/runwise-platform](https://github.com/pagarevijayy/runwise-platform).
