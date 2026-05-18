from app.config import settings
from app.models.scan import ScanResponse, SourceResult, Verdict


def aggregate(results: list[SourceResult]) -> Verdict:
    """Worst-case wins: any malicious vote → malicious; etc."""
    if any(r.verdict == Verdict.MALICIOUS for r in results):
        return Verdict.MALICIOUS
    if any(r.verdict == Verdict.SUSPICIOUS for r in results):
        return Verdict.SUSPICIOUS
    if any(r.verdict == Verdict.CLEAN for r in results):
        return Verdict.CLEAN
    return Verdict.UNKNOWN


def cache_ttl_for(verdict: Verdict) -> int:
    return {
        Verdict.MALICIOUS: settings.cache_ttl_malicious,
        Verdict.SUSPICIOUS: settings.cache_ttl_suspicious,
        Verdict.CLEAN: settings.cache_ttl_clean,
        Verdict.UNKNOWN: settings.cache_ttl_unknown,
    }[verdict]


def build_response(results: list[SourceResult]) -> ScanResponse:
    verdict = aggregate(results)
    return ScanResponse(
        verdict=verdict,
        sources=results,
        cached=False,
        cache_ttl=cache_ttl_for(verdict),
    )
