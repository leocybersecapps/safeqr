import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.models.scan import ScanRequest, ScanResponse
from app.services.auth import verify_app_check
from app.services.cache import url_hash
from app.services.normalizer import normalize_url
from app.services.orchestrator import build_response

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["scan"])


@router.post(
    "/scan",
    response_model=ScanResponse,
    dependencies=[Depends(verify_app_check)],
)
async def scan(req: ScanRequest, request: Request) -> ScanResponse:
    try:
        normalized = normalize_url(str(req.url))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    key = url_hash(normalized)

    cache = request.app.state.cache
    cached = await cache.get(key)
    if cached is not None:
        cached.cached = True
        logger.info("hash=%s cached verdict=%s", key[:12], cached.verdict.value)
        return cached

    upstreams = request.app.state.upstreams
    results = await upstreams.lookup_all(normalized)
    response = build_response(results)
    await cache.set(key, response, response.cache_ttl)

    logger.info(
        "hash=%s fresh verdict=%s sources=%d",
        key[:12], response.verdict.value, len(results),
    )
    return response
