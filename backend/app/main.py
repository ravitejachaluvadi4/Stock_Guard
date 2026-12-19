from fastapi import FastAPI

from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="Inventory and warehouse operations API.",
    version="0.1.0",
    debug=settings.debug,
)


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    """Report whether the API process is responding."""
    return {"status": "ok", "application": settings.app_name}
