+++
title = "Practice Parking 3D"
description = "India-first 3D browser driving and parking simulator with right-hand-drive physics and 9 drills."
status = "Active"
category = "3D Web App"
year = "2026"
featured = true
weight = 2
tech = ["TypeScript", "React", "Three.js", "React Three Fiber", "Zustand", "Tailwind CSS", "Puppeteer"]
github_url = "https://github.com/pagarevijayy/driving-simulator"
+++

## Overview

Practice Parking is an India-first browser 3D driving and parking simulator built around right-hand-drive (RHD) hatchback geometry, left-side traffic, and metric spatial cues. It ships with Free Drive plus 9 structured parking/manoeuvre drills across Practice and Exam modes.

## Why I Built It

Most browser driving games assume left-hand-drive vehicles and US/EU road layouts. Learners in India rarely have an interactive way to practice mirror judgement, kerb alignment, hill-start rollback, and tight parallel/reverse parking from a realistic RHD cockpit perspective.

## What I Was Exploring

- Building responsive 60fps 3D vehicle simulation and cockpit mirrors in React + WebGL without React re-render bottlenecks.
- Modeling clean contracts between deterministic vehicle physics, drill evaluation state, and 3D scene rendering.
- Automated headless browser smoke verification (`Puppeteer`) for WebGL/Three.js applications.

## How It Works

The codebase cleanly separates simulation, rendering, drills, and UI:

- **Simulation (`src/sim/`):** Bicycle-model arcade physics, shared road/curb/lane geometry contracts (`road.ts`), and `TrafficConfiguration` (`config.ts`) driving RHD and left-hand traffic rules.
- **3D Scene (`src/three/`):** Procedural bevelled RHD hatchback, live Driver View reflective mirrors, 4 switchable cameras (Driver, Top, Chase, Reverse), and 96 m recycled Free Drive road tiles.
- **Drills & HUD (`src/drills/`, `src/ui/`):** 9 manoeuvre contracts with collision-aware scoring, Exam freeze/retry, Hill Start rollback, and keyboard + SVG steering-wheel touch controls.

## Interesting Problems

- **Decoupling 60fps Render Loops from React UI:** Running physics and mesh transforms inside `useFrame` while throttling Zustand store updates to ~10 Hz keeps the HUD responsive without triggering 60fps React reconciliation overhead.
- **Live RHD Mirror Geometry:** Rendering accurate side/rear mirror sightlines inside a single WebGL canvas while keeping frame times smooth on laptop GPUs.

## Current Status

Active v0.1 prototype with all 9 drills, Free Drive, and headless smoke tests live in the repository. Planned next milestones include manoeuvre-specific coaching phases and GLTF vehicle assets.
