import logging

from fastapi import Header, HTTPException, status

from app.config import settings

logger = logging.getLogger(__name__)

_firebase_initialized = False


def _ensure_firebase() -> None:
    """Initialize the Firebase Admin SDK once per process.

    Uses the GOOGLE_APPLICATION_CREDENTIALS env var (path to a service-account
    JSON) — same pattern Google's other tooling uses.
    """
    global _firebase_initialized
    if _firebase_initialized:
        return
    import firebase_admin

    if not firebase_admin._apps:
        firebase_admin.initialize_app()
    _firebase_initialized = True


async def verify_app_check(
    x_firebase_appcheck: str | None = Header(default=None, alias="X-Firebase-AppCheck"),
) -> None:
    """FastAPI dependency: validates a Play Integrity App Check token.

    Disabled when FIREBASE_APP_CHECK_ENABLED=false (local dev).
    """
    if not settings.firebase_app_check_enabled:
        return

    if not x_firebase_appcheck:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="missing app check token",
        )

    try:
        _ensure_firebase()
        from firebase_admin import app_check
        app_check.verify_token(x_firebase_appcheck)
    except Exception as exc:
        logger.warning("app check verification failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid app check token",
        )
