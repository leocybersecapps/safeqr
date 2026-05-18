# SafeQR backend

FastAPI service that aggregates URL reputation from Google Safe Browsing, VirusTotal and urlscan.io, with a Redis cache and Caddy reverse proxy. Designed to run on a small VPS via Docker Compose.

## What it does

```
POST /v1/scan { "url": "https://..." }
  ↓
normalize URL  (strip fragment, drop utm_/fbclid/gclid, sort query)
  ↓
sha256(normalized) → cache key
  ↓
Redis hit?  → return cached verdict
  ↓ miss
fan-out in parallel to all configured providers (with timeout)
  ↓
aggregate verdict (malicious > suspicious > clean > unknown)
  ↓
cache with TTL based on verdict, return
```

The backend logs only `hash[:12] verdict source_count` per scan. It never logs the URL, the client IP, or any device identifier.

## Run locally

```bash
cp .env.example .env
# Fill in at least GOOGLE_SAFE_BROWSING_API_KEY and VIRUSTOTAL_API_KEY.
# Leave FIREBASE_APP_CHECK_ENABLED=false for local development.

docker compose up --build
```

The api container binds to `127.0.0.1:8000` on the host (loopback only). To smoke-test:

```bash
curl -s -X POST http://127.0.0.1:8000/v1/scan \
  -H 'content-type: application/json' \
  -d '{"url":"https://www.example.com/"}'
```

For a known-bad test URL, see Google Safe Browsing's published test entries in their developer docs (search for "Safe Browsing test URLs"). They are intentionally omitted from this README to avoid triggering reputation scanners on your dev machine.

## Run tests

```bash
cd api
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

## Deploy on a VPS

1. Point a DNS A record (e.g. `safeqr.yourdomain.tld`) at your VPS.
2. `git clone` this repo on the VPS.
3. `cp backend/.env.example backend/.env` and fill in `DOMAIN`, API keys, and `FIREBASE_APP_CHECK_ENABLED=true`.
4. Place your Firebase service-account JSON at `backend/api/firebase-credentials.json` and set `GOOGLE_APPLICATION_CREDENTIALS=/app/firebase-credentials.json` in `.env` (or mount it via a docker-compose override).
5. `cd backend && docker compose up -d --build`.

Caddy will obtain a Let's Encrypt cert automatically on first start.

## Architecture decisions

| Choice | Why |
| --- | --- |
| Redis with `--save ""` | Cache only — no disk persistence of URL hashes. |
| Caddy strips `X-Forwarded-For` | Backend doesn't need client IPs and won't accidentally log them. |
| `EXPOSE_DOCS=false` in prod | `/docs` is convenient in dev but unnecessary attack surface in prod. |
| App Check via `X-Firebase-AppCheck` header | Standard Firebase pattern; SDK validates Play Integrity attestation server-side. |
| Provider timeouts isolated per call | A slow VirusTotal won't sink the whole scan. |
| api bound to `127.0.0.1` only | All public traffic must enter via Caddy. |
