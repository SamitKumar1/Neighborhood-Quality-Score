"""Cross-locality future infrastructure project intelligence endpoint."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.indicators import FutureInfrastructureRegistryResponse
from app.services.indicator_service import IndicatorService

router = APIRouter(prefix="/future-infrastructure", tags=["future-infrastructure"])


@router.get(
    "",
    response_model=FutureInfrastructureRegistryResponse,
    summary="List infrastructure projects with verified lifecycle status and locality associations",
)
def list_future_infrastructure(
    status: str | None = Query(
        default=None,
        description="Optional lifecycle status filter (proposed, announced, approved, under_construction, operational, etc.)",
    ),
    include_operational: bool = Query(
        default=False,
        description="Include operational baseline projects (INFRA-01..07) separately from future/proposed projects.",
    ),
    db: Session = Depends(get_db),
) -> FutureInfrastructureRegistryResponse:
    return IndicatorService.get_future_infrastructure_registry(
        db, status=status, include_operational=include_operational
    )
