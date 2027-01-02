+++
title = "Plagiarism API & Rate Limiter"
description = "Python plagiarism detection API with Flask, Kong Gateway, token/leaky-bucket rate limiters, and ML classifier."
status = "Shipped"
stage = "OSS"
category = "Backend & ML"
year = "2025"
last_synced = "2027-01-02"
visibility = "public"
featured = false
weight = 7
proof = "Token-bucket & leaky-bucket rate limiters behind Kong Gateway with logistic regression classifier."
tech = ["Python", "Flask", "Kong Gateway", "scikit-learn", "Streamlit", "Rate Limiting"]
github_url = "https://github.com/pagarevijayy/plagiarism-api-rate-limiter"
+++

## Overview

A backend and ML systems project combining text plagiarism detection (highlight matching and a logistic regression classification pipeline) with production API traffic controls—implementing **token-bucket** and **leaky-bucket** rate limiters alongside **Kong Gateway** routing.

## Why I Built It

Most ML coursework stops at a notebook. I wanted to wrap a working text-similarity and classification model inside a real HTTP service boundary with explicit rate-limiting algorithms, gateway configuration, and an interactive client UI.

## What I Was Exploring

- Comparing **token-bucket** (burst-tolerant) vs. **leaky-bucket** (smooth-outflow) rate-limiting behavior on an API endpoint.
- Combining exact substring/highlight matching with a trained `scikit-learn` logistic regression model for plagiarism scoring.
- Integrating Kong API Gateway in front of a Python Flask backend and Streamlit frontend.

## How It Works

The repository houses two complementary setups:

- **`plagiarism_app/`:** Flask REST API paired with a Streamlit frontend, highlight matching engine, explicit token/leaky-bucket rate-limiting implementations, and Kong Gateway configuration.
- **`plagiarism_checker/`:** Standalone Streamlit UI backed by a logistic regression training and inference pipeline.

## Interesting Problems

- **Algorithmic Traffic Shaping:** Implementing both token-bucket and leaky-bucket mechanics cleanly so burst behavior vs. steady-rate enforcement can be tested directly against live API requests.
- **Explainable Scoring:** Surfacing matched highlight spans in the UI rather than returning only an opaque similarity score.

## Current Status

Open source on GitHub with both Flask/Kong API and Streamlit/ML modules documented.
