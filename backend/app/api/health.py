"""Health and database readiness endpoints."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.database.connection import check_database_connection

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Confirm that the backend application process is running."""
    return {
        "status": "healthy",
        "service": "neighbourhood-quality-score",
    }


@router.get("/health/ready")
def readiness_check():
    """Verify PostgreSQL/PostGIS connectivity for load balancers and smoke tests."""
    try:
        check_database_connection()
        return {"status": "ready", "database": "connected"}
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "database": "disconnected"},
        )
