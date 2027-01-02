+++
title = "Kids Video Studio"
description = "Code-driven Swift CoreGraphics 30fps renderer and Python TTS/audio pipeline for 16:9 and 9:16 videos."
status = "Shipped"
stage = "OSS"
category = "Media Pipeline"
year = "2026"
last_synced = "2027-01-02"
visibility = "public"
featured = true
weight = 4
proof = "Deterministic 16:9 & 9:16 30fps Swift CoreGraphics renders from one episode.json spec."
tech = ["Swift", "CoreGraphics", "Python", "TTS", "Audio Synthesis", "CLI"]
github_url = "https://github.com/pagarevijayy/kids-video-studio"
+++

## Overview

Kids Video Studio is a reusable, code-driven animation and audio production pipeline that generates 16:9 (1080p) long-form YouTube kids videos and 9:16 (1080×1920) Shorts from declarative `episode.json` specs.

## Why I Built It

Manually animating recurring educational series (alphabet flashcards, nursery rhymes with word-by-word karaoke highlighting, and quiz reveals) in GUI video editors is slow and repetitive. I wanted a deterministic "video-as-code" engine where new episodes are authored as structured JSON.

## What I Was Exploring

- Combining native macOS **Swift CoreGraphics** for crisp, fast 30fps 2D rendering with **Python** for audio synthesis and CLI orchestration.
- Supporting declarative scene primitives (`intro`, `flashcard`, `rhyme_stanza`, `quiz_reveal`, `outro`) across both landscape and vertical aspect ratios from a single definition.
- Making voice generation pluggable across cloud neural voices and local/prerecorded tracks.

## How It Works

A single orchestrator CLI (`studio/build_episode.py`) reads an `episode.json` manifest and coordinates three subsystems:

1. **Sprite Pipeline (`studio/sprites/`):** `split_grid.swift` and `extract_sprite.swift` slice 2×2 character sheets and flood-fill transparent PNG assets.
2. **Audio & Pluggable TTS (`studio/audio/`):** `music_synth.py` and `tts_provider.py` synthesize music beds/SFX and fetch narration via ElevenLabs, OpenAI `gpt-4o-mini-tts`, `edge-tts`, or prerecorded clips.
3. **Native Renderer (`studio/renderer/`):** `render_episode.swift` drives 30fps CoreGraphics frame rendering for 16:9 and 9:16 targets before muxing into final MP4 + metadata.

## Interesting Problems

- **Dual-Aspect Layout Determinism:** Keeping character proportions, karaoke word timing, and safe margins consistent across both 1920×1080 and 1080×1920 exports from one episode spec.
- **Asset Extraction Without Manual Masking:** Automating clean sprite isolation from generated grids via flood-fill transparency in Swift.

## Current Status

Shipped and open source on GitHub with working flashcard and karaoke nursery-rhyme episodes (`001_abc_yummy_fruits`, `002_twinkle_star_poem`).
