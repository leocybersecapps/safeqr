import httpx

from app.models.scan import SourceResult, Verdict
from app.services.upstream.base import UpstreamProvider

ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"

THREAT_TYPES = [
    "MALWARE",
    "SOCIAL_ENGINEERING",
    "UNWANTED_SOFTWARE",
    "POTENTIALLY_HARMFUL_APPLICATION",
]


class GoogleSafeBrowsing(UpstreamProvider):
    name = "google_safe_browsing"

    def __init__(self, client: httpx.AsyncClient, api_key: str):
        super().__init__(client)
        self._api_key = api_key

    async def lookup(self, url: str) -> SourceResult:
        # Lookup API is simpler but sends the full URL to Google. For a fully
        # privacy-preserving setup, migrate to the Update API (hash-prefix).
        payload = {
            "client": {"clientId": "safeqr", "clientVersion": "0.1.0"},
            "threatInfo": {
                "threatTypes": THREAT_TYPES,
                "platformTypes": ["ANY_PLATFORM"],
                "threatEntryTypes": ["URL"],
                "threatEntries": [{"url": url}],
            },
        }
        resp = await self._client.post(ENDPOINT, params={"key": self._api_key}, json=payload)
        resp.raise_for_status()
        matches = resp.json().get("matches") or []
        if matches:
            kinds = ",".join(m.get("threatType", "?") for m in matches)
            return SourceResult(source=self.name, verdict=Verdict.MALICIOUS, detail=kinds)
        return SourceResult(source=self.name, verdict=Verdict.CLEAN)
