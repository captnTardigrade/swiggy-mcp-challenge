# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Analysis project for Swiggy Partner App (Google Play Store) user reviews. Scrapes reviews via `gplay-scraper`, stores them as CSV, and runs local insight extraction (theme detection, rating trends, word frequency, etc.).

## Commands

```bash
# Install dependencies (uses uv, not pip)
uv sync

# Scrape reviews from Google Play Store
uv run python main.py

# Run local review analysis report
uv run python analyze_reviews.py
```

## Architecture

- **main.py** — Scraper entry point. Uses `gplay-scraper` to pull reviews for `in.swiggy.partnerapp`, exports to timestamped CSV (`reviews_<timestamp>.csv`).
- **analyze_reviews.py** — Standalone analysis script. Reads the CSV and prints a text report covering: overview stats, monthly trends, app version analysis, keyword-based theme extraction, word frequency, top negative reviews, and sample reviews per theme. Theme keywords are defined in the `THEMES` dict at the top.
- **analysis.ipynb** — Jupyter notebook for ad-hoc exploration of the review data.

## Key Details

- Python 3.13, managed with `uv`
- Review CSV has columns: `reviewId`, `userName`, `score`, `content`, `thumbsUpCount`, `appVersion`, `at`
- ~12,700 reviews spanning 2015–2026
- Windows environment — stdout encoding is forced to UTF-8 in analyze script to handle Unicode (₹ symbol, etc.)
