+++
title = "AI Content Harness"
description = "Local-first multimodal CV & NLP pipeline turning source videos into 9:16 social reels."
status = "Shipped"
stage = "OSS / Research"
category = "AI System"
year = "2026"
last_synced = "2027-01-02"
visibility = "public"
featured = true
weight = 1
proof = "0.595 multimodal keyword overlap vs. 0.048 transcript-only; 0.632 OCR F1 on ICDAR 2015."
tech = ["Python", "PyTorch", "Whisper", "SmolVLM", "Ollama", "OpenCV", "FFmpeg", "Tesseract OCR"]
live_url = "/dissertation"
github_url = "https://github.com/pagarevijayy/ai-content-harness"
+++

## Overview

AI Content Harness (`smva`) is a local-first multimodal video automation system built for my M.Tech Software Engineering dissertation at BITS Pilani. It takes source videos and transforms them into 9:16 vertical reels with active-region reframing, branded hook overlays, and LLM-generated captions and hashtags.

## Why I Built It

Most AI content tools are cloud-locked wrappers that upload raw media to third-party APIs and treat visual frames, speech, and on-screen text independently. I wanted a reproducible, local-first pipeline that fuses visual, audio, and OCR signals on consumer hardware.

## What I Was Exploring

- Combining **ASR** (`openai-whisper`), **OCR** (`pytesseract` + `pyvips`), and **Vision-Language captioning** (`SmolVLM-500M-Instruct`, `Moondream2`, `BLIP`) into a unified local LLM (`qwen2.5:3b-instruct` via Ollama) fusion stage.
- Whether multimodal signal fusion measurably improves topic/keyword alignment over any single modality alone.
- Fitting a multi-model CV + NLP pipeline comfortably inside **8GB Apple Silicon** unified memory.

## How It Works

The pipeline separates extraction, understanding, and video assembly into modular Python stages:

1. **Audio & Visual Signal Extraction:** `openai-whisper` transcribes speech, `pytesseract` extracts on-screen text with semantic cleanup, and a vision-language backend (`SmolVLM-500M-Instruct` by default) generates frame descriptions.
2. **Multimodal Fusion:** Signals are fused and passed to a local `qwen2.5:3b-instruct` model via Ollama to produce hooks, captions, and hashtags.
3. **Reframing & Overlay Assembly:** Active-region detection (`OpenCV` / `scikit-image`) guides 9:16 cropping before `MoviePy` and `FFmpeg` composite branded overlays.

## Interesting Problems

- **8GB Apple Silicon Memory Constraints:** Loading Whisper, SmolVLM, and Ollama simultaneously triggers severe swap pressure. I solved this with sequential lazy loading/unloading, explicit `gc.collect()`, and `torch.mps.empty_cache()` between stages.
- **Noisy Raw OCR vs. Semantic Signal:** Raw Tesseract output scored `0.312` F1 on ICDAR 2015 benchmarks; adding semantic filtering and cleanup lifted OCR F1 to `0.632`.
- **Quantifying Multimodal Fusion:** Benchmarking against single-modality baselines showed multimodal fusion reached **`0.595`** keyword overlap vs. `0.560` (OCR-only), `0.167` (Vision-only), and `0.048` (Transcript-only), alongside `0.119` average LibriSpeech WER.

## Current Status

Completed as my M.Tech dissertation at BITS Pilani with full benchmark scripts and final report, and published open source on GitHub.
