from __future__ import annotations

import hashlib
import json
import logging

import redis.asyncio as redis

from app.models.scan import ScanResponse

logger = logging.getLogger(__name__)


def url_hash(normalized_url: str) -> str:
    return hashlib.sha256(normalized_url.encode("utf-8")).hexdigest()


class CacheClient:
    def __init__(self, client: redis.Redis):
        self._client = client

    @classmethod
    async def connect(cls, url: str) -> "CacheClient":
        client = redis.from_url(url, encoding="utf-8", decode_responses=True)
        await client.ping()
        return cls(client)

    async def close(self) -> None:
        await self._client.aclose()

    async def get(self, key: str) -> ScanResponse | None:
        raw = await self._client.get(f"scan:{key}")
        if not raw:
            return None
        try:
            return ScanResponse(**json.loads(raw))
        except Exception:
            logger.exception("invalid cached entry")
            return None

    async def set(self, key: str, response: ScanResponse, ttl: int) -> None:
        await self._client.set(
            f"scan:{key}",
            response.model_dump_json(),
            ex=ttl,
        )
