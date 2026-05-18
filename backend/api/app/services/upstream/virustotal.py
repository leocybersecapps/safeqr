import base64

import httpx

from app.models.scan import SourceResult, Verdict
from app.services.upstream.base import UpstreamProvider

ENDPOINT_TEMPLATE = "https://www.virustotal.com/api/v3/urls/{url_id}"


def _vt_url_id(url: str) -> str:
    # VT identifies URLs by url-safe base64 of the URL string, no padding.
    return base64.urlsafe_b64encode(url.encode("utf-8")).decode("ascii").rstrip("=")


class VirusTotal(UpstreamProvider):
    name = "virustotal"

    def __init__(self, client: httpx.AsyncClient, api_key: str):
        super().__init__(client)
        self._api_key = api_key

    async def lookup(self, url: str) -> SourceResult:
        url_id = _vt_url_id(url)
        resp = await self._client.get(
            ENDPOINT_TEMPLATE.format(url_id=url_id),
            headers={"x-apikey": self._api_key},
        )
        if resp.status_code == 404:
            return SourceResult(source=self.name, verdict=Verdict.UNKNOWN, detail="no prior analysis")
        resp.raise_for_status()
        stats = resp.json().get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
        malicious = int(stats.get("malicious", 0))
        suspicious = int(stats.get("suspicious", 0))

        # Single-engine flags are noisy; require ≥2 malicious votes to call it malicious.
        if malicious >= 2:
            return SourceResult(source=self.name, verdict=Verdict.MALICIOUS, detail=f"{malicious} engines")
        if malicious == 1 or suspicious >= 1:
            return SourceResult(
                source=self.name,
                verdict=Verdict.SUSPICIOUS,
                detail=f"m={malicious} s={suspicious}",
            )
        return SourceResult(source=self.name, verdict=Verdict.CLEAN)
