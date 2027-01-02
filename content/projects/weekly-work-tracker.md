+++
title = "Weekly Work Tracker"
description = "Privacy-first weekly task tracker with browser persistence, P2P cross-device sync, and Playwright E2E tests."
status = "Shipped"
stage = "Production"
category = "Tool"
year = "2025"
last_synced = "2027-01-02"
visibility = "public"
featured = false
weight = 6
proof = "Zero-auth local-first state with P2P sync and Playwright E2E coverage."
tech = ["JavaScript", "Node.js", "P2P Sync", "LocalStorage", "Playwright"]
live_url = "https://weekly-work-tracker.vercel.app"
github_url = "https://github.com/pagarevijayy/weekly-work-tracker"
+++

## Overview

Weekly Work Tracker is a lightweight, zero-signup productivity tool for capturing daily tasks, tagging difficulty levels (`hard`, `medium`, `easy`, `chill`), and tracking weekly execution—with primary data stored locally on-device and optional peer-to-peer cross-device sync.

## Why I Built It

I built a habit of jotting daily tasks on paper and crossing them off. When Notion AI and ChatGPT-generated templates felt bloated and rigid, I built the exact personal software I wanted instead of settling for a template.

## What I Was Exploring

- **Local-first + P2P sync:** Keeping browser storage as the source of truth without accounts or cloud databases, while still letting users sync across devices.
- **AI-native prototyping + real testing:** Moving quickly from initial AI-assisted prototype to hardened Node + **Playwright E2E** coverage (`playwright.config.js`).

## How It Works

The frontend runs locally against on-device state with a weekly cadence and difficulty-weighted task model, backed by a lightweight Node `server.js` and peer-to-peer cross-device sync. End-to-end flows are verified with Playwright tests (`tests/`).

## Interesting Problems

- **Zero-Auth Cross-Device Continuity:** Supporting multi-device state transfer via P2P sync without forcing users to create accounts or store personal task data in a hosted database.
- **Paper-Fast Interaction:** Keeping task entry and daily check-offs frictionless enough to replace sticky notes on a desk.

## Current Status

Live at [weekly-work-tracker.vercel.app](https://weekly-work-tracker.vercel.app) and open source on GitHub.
