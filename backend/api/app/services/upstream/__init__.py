from __future__ import annotations

import asyncio
import logging

import httpx

from app.config import Settings
from app.models.scan import SourceResult, Verdict
from app.services.upstream.base import UpstreamProvider
from app.services.upstream.google_safe_browsing import GoogleSafeBrowsing
from app.services.upstream.urlscan import UrlScan
from app.services.upstream.virustotal import VirusTotal

logger = logging.getLogger(__name__)


class UpstreamRegistry:
    def __init__(
        self,
        providers: list[UpstreamProvider],
        client: httpx.AsyncClient,
        timeout: float,
    ):
        self._providers = providers
        self._client = client
        self._timeout = timeout

    @classmethod
    def from_settings(cls, settings: Settings) -> "UpstreamRegistry":
        client = httpx.AsyncClient(timeout=settings.upstream_timeout)
        providers: list[UpstreamProvider] = []
        if settings.google_safe_browsing_api_key:
            providers.append(GoogleSafeBrowsing(client, settings.google_safe_browsing_api_key))
        if settings.virustotal_api_key:
            providers.append(VirusTotal(client, settings.virustotal_api_key))
        # urlscan works anonymously, just with stricter rate limits
        providers.append(UrlScan(client, settings.urlscan_api_key))

        if not providers:
            logger.warning("no upstream providers configured — all scans will be UNKNOWN")
        return cls(providers, client, settings.upstream_timeout)

    async def close(self) -> None:
        await self._client.aclose()

    async def lookup_all(self, url: str) -> list[SourceResult]:
        async def safe(provider: UpstreamProvider) -> SourceResult:
            try:
                return await asyncio.wait_for(provider.lookup(url), timeout=self._timeout)
            except asyncio.TimeoutError:
                return SourceResult(source=provider.name, verdict=Verdict.UNKNOWN, detail="timeout")
            except Exception as exc:
                logger.warning("%s lookup failed: %s", provider.name, exc)
                return SourceResult(source=provider.name, verdict=Verdict.UNKNOWN, detail="error")

        return list(await asyncio.gather(*(safe(p) for p in self._providers)))
