"""Localities, overview, and comparison endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.locality import (
    LocalityComparisonResponse,
    LocalityDetailResponse,
    LocalityListResponse,
    LocalityOverviewResponse,
)
from app.services.locality_service import LocalityService

router = APIRouter(prefix="/localities", tags=["localities"])


@router.get(
    "",
    response_model=LocalityListResponse,
    summary="List canonical V1 pilot localities",
)
def list_localities(db: Session = Depends(get_db)) -> LocalityListResponse:
    """Return all canonical pilot localities with coordinates, confidence, and limitations."""
    return LocalityService.list_localities(db)


@router.get(
    "/compare",
    response_model=LocalityComparisonResponse,
    summary="Compare multiple localities side-by-side",
)
def compare_localities(
    ids: str = Query(..., description="Comma-separated locality codes (e.g. vasundhara,vaishali,indirapuram)"),
    db: Session = Depends(get_db),
) -> LocalityComparisonResponse:
    """Compare up to 5 localities across validated indicators without arbitrary rankings."""
    return LocalityService.compare_localities(db, ids)


@router.get(
    "/{locality_id}",
    response_model=LocalityDetailResponse,
    summary="Get locality details",
)
def get_locality(locality_id: str, db: Session = Depends(get_db)) -> LocalityDetailResponse:
    """Return canonical locality metadata, reference-point confidence, and available domains."""
    return LocalityService.get_locality_detail(db, locality_id)


@router.get(
    "/{locality_id}/overview",
    response_model=LocalityOverviewResponse,
    summary="Get locality multi-domain overview",
)
def get_locality_overview(locality_id: str, db: Session = Depends(get_db)) -> LocalityOverviewResponse:
    """Assemble validated indicator summaries and explicit missingness disclosures (99acres excluded)."""
    return LocalityService.get_locality_overview(db, locality_id)
