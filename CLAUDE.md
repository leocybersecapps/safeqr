# SafeQR — project notes for Claude Code

This file is auto-loaded by Claude Code at the start of each session in this directory. It captures the non-obvious context an assistant needs to be useful here without re-deriving everything from the code.

## What this is

An open-source Android app that scans QR codes and asks a privacy-respecting backend whether the embedded URL is malicious. Aggregates Google Safe Browsing, VirusTotal, and urlscan.io. Free for users, funded by a single non-invasive AdMob banner.

## Hard design constraints

These are non-negotiable. Push back on suggestions (mine or others') that drift from them:

- **Least privilege everywhere** — app permissions, backend access, API scopes.
- **No PII anywhere.** Backend stores only `sha256(normalized_url) → verdict` in an in-memory Redis cache. No URLs on disk, no client IP logging, no device identifiers tied to scan history. Caddy strips `X-Forwarded-For`. Redis has `--save ""` (no persistence).
- **No analytics about users or URLs.** Operational metrics (cache hit rate, upstream error rate, latency) are fine in principle because they don't touch client data — but only add them when there's a concrete need.
- **No interstitial ads between scan and verdict.** That's a safety screen.
- **OSS-friendly stack.** Common, well-documented choices over exotic ones, so contributors can replicate.

## Stack

| Layer | Choice |
| --- | --- |
| Android | Kotlin + Jetpack Compose, ML Kit Barcode + CameraX, Retrofit/OkHttp, Room (local cache) |
| Backend | FastAPI on a small VPS, Redis (in-memory only), Caddy reverse proxy |
| Auth (app→backend) | Firebase App Check with Play Integrity provider (Firebase used **only** for attestation) |
| Monetization | AdMob banner only (paid tier deferred to v2) |
| Analysis | Synchronous reputation lookups in v1; sandbox (Hybrid Analysis) deferred to v2 as async with push |

## Repo layout

```
backend/   FastAPI service + Redis + Caddy (Docker Compose)
android/   Kotlin app — not yet created (next session)
```

## Conventions

- **URL normalization** before hashing or upstream lookup: lowercase scheme/host, drop fragment, drop tracking params (`utm_*`, `fbclid`, `gclid`, etc.), sort query. See `backend/api/app/services/normalizer.py`.
- **Logs format**: `hash=<12 chars> <fresh|cached> verdict=<v> sources=<n>`. Never log full URL, IP, or user identifier.
- **Provider isolation**: each upstream call has its own timeout (`UPSTREAM_TIMEOUT`). One slow provider must not block the response.
- **Verdict aggregation**: worst-case wins (any malicious → malicious; any suspicious → suspicious; etc.). See `services/orchestrator.py`.

## Dev environment quirks

- **Don't include known-bad test URLs verbatim in source/docs** (e.g., Google Safe Browsing test strings). Many corporate email/endpoint security tools quarantine files containing them, which breaks contributor checkouts. Reference them in prose only ("see Google Safe Browsing's test URLs in their docs").
- Common local tools: `python`, `docker`. Backend dev tested on Windows (PowerShell) and Linux.

## Common commands

```powershell
# Backend (from backend/):
docker compose up --build              # full stack with TLS via Caddy
docker compose up api redis            # api + redis only (no TLS) — api on 127.0.0.1:8000

# Tests (from backend/api/):
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

## Roadmap

- **v1 (in progress)**
  - [x] Backend skeleton (this session)
  - [ ] Android app — Kotlin + Compose, scanner, API call, local Room cache
  - [ ] Firebase project + App Check setup
  - [ ] First deploy on VPS
- **v2**
  - [ ] Optional sandbox (Hybrid Analysis) as async "deep scan"
  - [ ] Paid tier (higher daily quota, no ads)
  - [ ] Migrate Google Safe Browsing to Update API (hash-prefix, fully privacy-preserving)
