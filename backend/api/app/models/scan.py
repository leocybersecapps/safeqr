from enum import Enum

from pydantic import BaseModel, Field, HttpUrl


class Verdict(str, Enum):
    MALICIOUS = "malicious"
    SUSPICIOUS = "suspicious"
    CLEAN = "clean"
    UNKNOWN = "unknown"


class ScanRequest(BaseModel):
    url: HttpUrl


class SourceResult(BaseModel):
    source: str
    verdict: Verdict
    detail: str | None = None


class ScanResponse(BaseModel):
    verdict: Verdict
    sources: list[SourceResult]
    cached: bool = False
    cache_ttl: int = Field(..., description="seconds until this verdict expires")
