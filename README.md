# SafeQR

Open-source QR code safety scanner for Android. Scans a QR, extracts the URL, and asks a privacy-respecting backend whether the URL is malicious — using free reputation feeds (Google Safe Browsing, VirusTotal, urlscan.io).

## Design principles

- **Least privilege** end-to-end. The Android app asks for the camera and (during a scan) network. Nothing else.
- **No PII, ever.** The backend never stores the URL itself, the user's IP, or any device identifier alongside scan history. Only `sha256(normalized_url) → verdict` lives in an in-memory cache.
- **Free for users**, funded by a single non-invasive AdMob banner. No interstitials between the scan and the verdict — that's a safety screen, not a place for ads.
- **Easy to self-host.** A single `docker-compose up` on any small VPS gets you the full backend.

## Repository layout

```
backend/   # FastAPI service + Redis + Caddy reverse proxy (Docker Compose)
android/   # Kotlin + Jetpack Compose app (added in a later commit)
```

## Quick start (backend)

See [backend/README.md](backend/README.md).

## License

MIT. See [LICENSE](LICENSE).
