+++
title = "RunWise"
description = "SSR-prerendered early-access platform for a personalized 5K + Apple Watch haptic running coach."
status = "Active"
category = "Product"
year = "2026"
featured = false
weight = 5
tech = ["React", "Vite SSR", "Tailwind CSS", "Supabase", "PostgreSQL RLS", "PostHog"]
live_url = "https://runwise.co.in"
+++

## Overview

RunWise (`runwise.co.in`) is the market-validation and early-access platform for a personalized beginner and returning-runner 5K coaching app combining adaptive phone training plans with Apple Watch wrist-guided haptic workouts.

## Why I Built It

Before investing months into native WatchOS and mobile app builds, I wanted a fast, SEO-indexed, instrumentation-backed validation funnel to test positioning, smartwatch ownership overlap, and willingness to pay among beginner runners.

## What I Was Exploring

- Custom **Vite SSR static prerendering** (`src/entry-server.jsx` → `dist/index.html`) for instant first paint and full crawlability without adopting a heavier meta-framework.
- End-to-end funnel telemetry combining **PostHog** behavioral events with structured **Supabase PostgreSQL** waitlists protected by Row-Level Security (RLS).

## How It Works

A custom build pipeline compiles both client and SSR bundles (`vite build` + `vite build --ssr`), prerenders static HTML alongside `sitemap.xml`, `robots.txt`, and Schema.org/OG metadata, and submits structured early-access survey responses directly to Supabase (`early_access_signups` with anonymous insert RLS policy, UTM attribution, and smartwatch/goal segmentation).

## Interesting Problems

- **Zero-Framework SSR SEO:** Achieving static-HTML speed, rich Schema.org metadata, and clean hydration on a lightweight React + Vite stack.
- **Secure Anonymous Signups:** Locking down Supabase Postgres tables with strict RLS insert-only policies so client submissions cannot read or mutate other signups.

## Current Status

Live validation funnel deployed at `runwise.co.in` with PostHog analytics and Supabase signup capture. *(Source repository kept private.)*
