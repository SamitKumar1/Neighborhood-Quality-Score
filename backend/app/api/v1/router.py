"""Combined v1 API router."""

from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.v1.indicators import router as indicators_router
from app.api.v1.infrastructure import router as infrastructure_router
from app.api.v1.localities import router as localities_router
from app.api.v1.ops import router as ops_router
from app.api.v1.real_estate import router as real_estate_router
from app.api.v1.scoring import router as scoring_router
from app.api.v1.sources import router as sources_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health_router)
api_v1_router.include_router(localities_router)
api_v1_router.include_router(indicators_router)
api_v1_router.include_router(infrastructure_router)
api_v1_router.include_router(real_estate_router)
api_v1_router.include_router(scoring_router)
api_v1_router.include_router(sources_router)
api_v1_router.include_router(ops_router)
