from urllib.parse import urlparse

import httpx

from app.models.scan import SourceResult, Verdict
from app.services.upstream.base import UpstreamProvider

ENDPOINT = "https://urlscan.io/api/v1/search/"


class UrlScan(UpstreamProvider):
    name = "urlscan"

    def __init__(self, client: httpx.AsyncClient, api_key: str | None):
        super().__init__(client)
        self._api_key = api_key

    async def lookup(self, url: str) -> SourceResult:
        host = urlparse(url).hostname or ""
        if not host:
            return SourceResult(source=self.name, verdict=Verdict.UNKNOWN, detail="no host")

        headers = {"API-Key": self._api_key} if self._api_key else {}
        resp = await self._client.get(
            ENDPOINT,
            params={"q": f"page.domain:{host}"},
            headers=headers,
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])
        if not results:
            return SourceResult(source=self.name, verdict=Verdict.UNKNOWN, detail="no prior scans")

        flagged = sum(
            1 for r in results
            if r.get("verdicts", {}).get("overall", {}).get("malicious")
        )
        if flagged > 0:
            return SourceResult(source=self.name, verdict=Verdict.SUSPICIOUS, detail=f"{flagged} prior flag(s)")
        return SourceResult(source=self.name, verdict=Verdict.CLEAN, detail=f"{len(results)} prior scans")
