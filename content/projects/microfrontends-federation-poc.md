+++
title = "Microfrontends Federation POC"
description = "Cross-bundler Module Federation 2.0 POC (Webpack 5 Host/Remotes + Vite Remote) with React singleton negotiation, semver mismatch handling, ErrorBoundary fallbacks, and a decoupled cross-app Event Bus."
status = "Shipped"
stage = "OSS / Demo"
category = "Architecture POC"
year = "2026"
last_synced = "2027-01-02"
visibility = "public"
featured = false
weight = 5
proof = "Webpack 5 ↔ Vite MF 2.0 with 1 shared React singleton, isolated remote failures, and 3 architecture guides."
tech = ["TypeScript", "Module Federation 2.0", "Webpack 5", "Vite", "React 18", "Event Bus"]
live_url = "https://microfrontends-federation-poc.vercel.app/"
github_url = "https://github.com/pagarevijayy/microfrontends-federation-poc"
+++

{{< arch_callout title="Cross-Bundler Federation Topology" subtitle="Webpack 5 Host ↔ Webpack Remotes + Vite Remote" >}}
```text {linenos=false}
            ┌────────────────────────────────────────────────────┐
            │  host-shell (Webpack 5 · MF 2.0 Runtime Plugin)    │
            │  Auth · RemoteBoundary · loaded-first share policy │
            └───┬────────────────────┬───────────────────────┬───┘
                │                    │                       │
      mf-manifest.json     mf-manifest.json        mf-manifest.json
                ▼                    ▼                       ▼
     ┌──────────────────┐ ┌──────────────────┐   ┌───────────────────────┐
     │ catalog-remote   │ │ checkout-remote  │   │ telemetry-vite-remote │
     │ (Webpack 5)      │ │ (Webpack 5)      │   │ (Vite · MF Plugin)    │
     │ ^1.0.0 match     │ │ ^2.0.0 mismatch  │   │ live event inspector  │
     └────────┬─────────┘ └────────┬─────────┘   └───────────┬───────────┘
              └──────────────┬─────┴─────────────────────────┘
                             ▼
            globalThis Event Bus + Auth Store (@mfe-poc/contracts)
            React 18 singleton (1 instance in memory)
```
{{< /arch_callout >}}

## Overview

A production-oriented **Module Federation 2.0** architecture POC demonstrating how independently built **Webpack 5** and **Vite** apps compose at runtime with shared React singletons, explicit semver mismatch handling, resilient failure boundaries, and a decoupled Auth & Event Bus.

## Key Engineering Guarantees

- **Async bootstrap boundary (`index.ts` → `import('./bootstrap')`):** Negotiates shared `react` / `react-dom` singletons before executing React, keeping **1 React instance in memory** across Webpack and Vite apps.
- **Cross-bundler interop:** `host-shell` (`@module-federation/enhanced/webpack`) consumes both Webpack remotes and a Vite remote (`@module-federation/vite`) via a unified `mf-manifest.json` contract.
- **Semver mismatch lab:** `checkout_remote` intentionally declares `@mfe-poc/shared-sdk: ^2.0.0` against the Host's `1.2.0` — warning safely with `strictVersion: false` and rejecting into `RemoteBoundary` when `STRICT_VERSION=true`.
- **Independent failure isolation:** `shareStrategy: 'loaded-first'` + a custom `errorLoadRemote` runtime plugin prevent a downed remote from breaking Host boot; `RemoteErrorBoundary` renders an isolated fallback with **Retry Remote**.
- **Decoupled cross-app state:** Avoids brittle React Context across bundler boundaries via a typed singleton store on `globalThis` + DOM `CustomEvent`.

## Production Deployment Note

For the live Vercel demo, a single unified build (`scripts/build-vercel.mjs`) serves the Host at `/` and the three independently built remotes under `/remotes/catalog/`, `/remotes/checkout/`, and `/remotes/telemetry/` with explicit CORS headers. Locally, `npm run dev` runs all four dev servers across ports `3000`–`3003`.

## Architecture Guides Included

1. `docs/01-architecture-and-how-mf-works.md` — Async bootstrap, `mf-manifest.json` vs. `remoteEntry.js`, Webpack ↔ Vite interop, CDN caching.
2. `docs/02-singleton-version-negotiation-and-failures.md` — Singleton mechanics, `strictVersion` vs. `loaded-first`, and 4 failure labs.
3. `docs/03-cross-app-state-auth-and-interview-qa.md` — Decoupled auth/event bus, CSS isolation, when *not* to use microfrontends, and 10 senior/staff Q&A.
