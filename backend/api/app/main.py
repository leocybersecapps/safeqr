from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.logging_config import setup_logging
from app.routers import health, scan
from app.services.cache import CacheClient
from app.services.upstream import UpstreamRegistry


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(settings.log_level)
    app.state.cache = await CacheClient.connect(settings.redis_url)
    app.state.upstreams = UpstreamRegistry.from_settings(settings)
    try:
        yield
    finally:
        await app.state.cache.close()
        await app.state.upstreams.close()


app = FastAPI(
    title="SafeQR API",
    version="0.1.0",
    docs_url="/docs" if settings.expose_docs else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.expose_docs else None,
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(scan.router)
