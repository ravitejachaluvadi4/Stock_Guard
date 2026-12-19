from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(tags=["System"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Liveness check: confirms that the API process is responding."""
    return {"status": "ok", "application": settings.app_name}
