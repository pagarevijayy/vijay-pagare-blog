+++
title = "Practice Parking 3D"
description = "3D browser driving & parking simulator with 10 drills + Free Drive, RHD/LHD modes, 5 live WebGL camera viewports, and Exam Mode."
status = "Active"
stage = "Production"
category = "3D Web App"
year = "2026"
last_synced = "2027-01-02"
visibility = "public"
featured = true
weight = 3
milestone = "Ongoing polish across 10 drills, RHD/LHD modes, Exam Mode & headless WebGL E2E checks"
proof = "5 live WebGL camera viewports inside one WebGL context at 60 fps."
tech = ["TypeScript", "React", "Three.js", "React Three Fiber", "Zustand", "Tailwind CSS", "Puppeteer"]
live_url = "https://driving.vijaypagare.in/"
github_url = "https://github.com/pagarevijayy/driving-simulator"
+++

## Overview

Practice Parking (`driving.vijaypagare.in`) is a zero-backend, real-time 3D browser driving and parking simulator built around **10 structured manoeuvres + infinite Free Drive**, supporting both **Right-Hand Drive (India, UK, AU)** and **Left-Hand Drive (US, EU)** traffic, **3 parametric vehicle profiles** (Hatchback, Sedan, SUV), closed-loop `1×`/`2×` automated demos, and **Exam Mode**.

## Why I Built It

Most browser driving games omit realistic mirror judgement and assume US/EU left-hand-drive layouts. Learners rarely have a zero-install, cockpit-accurate way to practice parallel parking, 90° bay alignment, reverse S-curve corridors, and hill-start rollback from real mirror sightlines.

## What I Was Exploring

- Running 5 live offscreen WebGL viewports (left/right ORVMs, center IRVM, 360° minimap, and auto-activating reverse camera) inside a **single WebGL context** at 60 fps.
- Decoupling hot-loop physics and mesh transforms from React state reconciliation.
- Automated headless WebGL E2E verification (`Puppeteer` + SwiftShader) asserting drill spawn poses, physics invariants, and mobile layout bounds.

## How It Works

The codebase cleanly separates simulation, rendering, drills, and UI:

- **Simulation (`src/sim/`):** Pure TypeScript Ackermann bicycle dynamics with speed-aware progressive steering, road-grade gravity for Hill Start rollback, 2D Oriented Bounding Box SAT collision (`obbIntersect`), 9-iteration binary-search impact clamping, and 6-zone centimeter proximity sensing.
- **5-Camera Single-Context WebGL Pipeline (`src/three/InCarCameras.tsx`):** Renders 3 live horizontally mirrored ORVM/IRVM mirrors, a 360° overhead minimap, and a reverse camera with dynamic steering lines into offscreen `THREE.WebGLRenderTarget` buffers—composited with a custom GLSL `roundedBoxSDF` bezel shader and ACES Filmic tone matching.
- **Drills & Streaming World (`src/drills/`, `src/three/StreamingRoadWorld.tsx`):** 10 manoeuvre contracts (Parallel, 90° Reverse/Forward Bay, 45° Angled, Tight-Spot Exit, Reverse S-Curve, 3-Point Turn, U-Turn, 8% Hill Start, Curb Reverse) driven by a closed-loop autopilot sharing the exact same `DriveInput` path as human players, plus a 9-tile (`96 m`) `InstancedMesh` streaming Free Drive ring.

## Interesting Problems

- **Decoupling 60 FPS Simulation from 20 Hz HUD:** Mutating a non-reactive `sim` object inside `useFrame` while throttling Zustand UI snapshots to ~20 Hz avoids React reconciliation and GC pressure in the hot loop.
- **Zero-Allocation Streaming World:** Recycling a fixed 9-tile sliding ring of `THREE.InstancedMesh` props deterministically by world tile ID keeps Free Drive memory flat.
- **Draggable Live Mirrors:** Keeping all 5 WebGL viewports and coaching panels draggable anywhere on screen while staying synchronized with the orthographic composite pass.

## Current Status

Live and publicly playable at [driving.vijaypagare.in](https://driving.vijaypagare.in/) with all 10 drills, Free Drive, RHD/LHD switching, Watch Demo, Exam Mode, mobile touch controls, and headless WebGL E2E smoke tests.
