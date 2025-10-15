# Lattice False Trails
Simple, opt-in tool to create low-volume, user-controlled browsing noise from an explicit allowlist. Dilutes behavioral profiles without scraping, hammering, or politics. Slow, sparse, respectful—honors robots.txt, declares user-agent, logs locally. No phoning home.

**Tagline:** Simple, opt-in tools to make surveillance expensive and autonomy easy.

## Why
Surveillance loves patterns. This adds respectful noise to yours by fetching benign public pages at randomized intervals you control.

## Features
- Allowlist-only (YAML); nothing happens unless you add domains
- Jittered intervals (default 45–120s), hourly cap, parallelism=1 by default
- robots.txt check + cache
- Local rotating logs
- Cross-platform (Win/macOS/Linux)

## Ethics
- Designed for personal privacy hardening—not for evading laws/ToS
- Low rate by default; don’t add sites that forbid automated requests
- Clear `User-Agent`, no impersonation

## Quick start
```bash
git clone YOUR_REPO_URL lattice-false-trails
cd lattice-false-trails
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp config.example.yaml config.yaml
# edit config.yaml (add your own allowlist)
python -m false_trails.runner
