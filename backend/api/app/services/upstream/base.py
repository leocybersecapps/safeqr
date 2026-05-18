from __future__ import annotations

from abc import ABC, abstractmethod

import httpx

from app.models.scan import SourceResult


class UpstreamProvider(ABC):
    name: str

    def __init__(self, client: httpx.AsyncClient):
        self._client = client

    @abstractmethod
    async def lookup(self, url: str) -> SourceResult: ...
