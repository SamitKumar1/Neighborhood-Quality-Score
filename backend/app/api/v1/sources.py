"""Public-safe source and dataset metadata endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.source import SourcesResponse
from app.services.source_service import SourceService

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("", response_model=SourcesResponse, summary="List data sources and publication eligibility")
def list_sources(db: Session = Depends(get_db)) -> SourcesResponse:
    """Return provenance, attribution, and eligibility metadata without exposing restricted observations."""
    return SourceService.list_sources(db)
