"""Indicator data-access endpoints (AQI, Schools, Healthcare, Green Cover, Transit, Crime, Prices)."""

from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.indicators import (
    AqiResponse,
    CrimeResponse,
    FutureInfrastructureResponse,
    GreenCoverResponse,
    HealthcareResponse,
    PropertyPricesResponse,
    SchoolsResponse,
    TransitResponse,
)
from app.services.indicator_service import IndicatorService
from app.services.locality_service import LocalityService

router = APIRouter(prefix="/localities/{locality_id}", tags=["indicators"])


@router.get("/aqi", response_model=AqiResponse, summary="Get station-level AQI context and observations")
def get_locality_aqi(
    locality_id: str,
    pollutant: str | None = Query(default=None, description="Filter by V1 pollutant: PM2.5, PM10, NO2, SO2, NH3"),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> AqiResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_aqi(db, loc, pollutant=pollutant, start_date=start_date, end_date=end_date, limit=limit, offset=offset)


@router.get("/schools", response_model=SchoolsResponse, summary="Get nearby education facilities")
def get_locality_schools(
    locality_id: str,
    radius_km: float = Query(default=5.0, ge=0.1, le=10.0),
    category: str | None = Query(default=None, description="school, college, kindergarten, university"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> SchoolsResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_schools(db, loc, radius_km=radius_km, category=category, limit=limit, offset=offset)


@router.get("/healthcare", response_model=HealthcareResponse, summary="Get nearby healthcare facilities")
def get_locality_healthcare(
    locality_id: str,
    radius_km: float = Query(default=5.0, ge=0.1, le=10.0),
    category: str | None = Query(default=None, description="hospital, clinic, pharmacy, doctors, centre, dentist, diagnostic_laboratory"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> HealthcareResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_healthcare(db, loc, radius_km=radius_km, category=category, limit=limit, offset=offset)


@router.get("/green-cover", response_model=GreenCoverResponse, summary="Get Sentinel-2 NDVI and OSM green spaces")
def get_locality_green_cover(
    locality_id: str,
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> GreenCoverResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_green_cover(db, loc, start_date=start_date, end_date=end_date, limit=limit, offset=offset)


@router.get("/transit", response_model=TransitResponse, summary="Get operational transit and road corridor proximity")
def get_locality_transit(
    locality_id: str,
    infrastructure_type: str | None = Query(default=None, description="metro_station, rrts_station, expressway, elevated_road, arterial_road"),
    db: Session = Depends(get_db),
) -> TransitResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_transit(db, loc, infrastructure_type=infrastructure_type)


@router.get("/crime", response_model=CrimeResponse, summary="Get Ghaziabad district and metro-city crime context")
def get_locality_crime(
    locality_id: str,
    year: int | None = Query(default=None, ge=2010, le=2030),
    crime_category: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> CrimeResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_crime(db, loc, year=year, crime_category=crime_category, limit=limit, offset=offset)


@router.get(
    "/property-prices",
    response_model=PropertyPricesResponse,
    summary="Get publication-eligible property market context (99acres gated)",
)
def get_locality_property_prices(
    locality_id: str,
    db: Session = Depends(get_db),
) -> PropertyPricesResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_property_prices(db, loc)


@router.get(
    "/future-infrastructure",
    response_model=FutureInfrastructureResponse,
    summary="Get proposed future infrastructure projects (excluded from Current Quality Score)",
)
def get_locality_future_infrastructure(
    locality_id: str,
    db: Session = Depends(get_db),
) -> FutureInfrastructureResponse:
    loc = LocalityService.get_locality_or_404(db, locality_id)
    return IndicatorService.get_future_infrastructure(db, loc)
