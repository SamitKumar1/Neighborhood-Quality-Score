"""Service layer for localities, overview, and comparison endpoints."""

from sqlalchemy.orm import Session

from app.core.errors import InvalidParameterError, ResourceNotFoundError
from app.models.core import Locality
from app.repositories.locality_repository import LocalityRepository
from app.schemas.common import MissingnessStatus
from app.schemas.locality import (
    LocalityComparisonResponse,
    LocalityDetailResponse,
    LocalityListResponse,
    LocalityOverviewResponse,
    LocalitySummary,
)
from app.services.indicator_service import IndicatorService

_GLOBAL_DISCLOSURES = [
    "No composite Current Quality Score is computed in V1; indicators are presented independently.",
    "Mohan Nagar uses a low-confidence OSM metro/railway station proxy (node:6397652318); no official ward boundaries exist.",
    "Water Availability and Power Reliability are unavailable for V1 and never imputed as zero.",
    "99acres locality asking prices are gated pending redistribution licensing clearance.",
]


def _to_summary(loc: Locality) -> LocalitySummary:
    return LocalitySummary(
        locality_code=loc.locality_code,
        name=loc.name,
        city=loc.city,
        district=loc.district,
        state=loc.state,
        latitude=float(loc.latitude),
        longitude=float(loc.longitude),
        coordinate_confidence=loc.coordinate_confidence,
        reference_point_type=loc.reference_point_type,
        boundary_availability_status=loc.boundary_availability_status,
        limitations=loc.limitations,
        data_availability={
            "aqi": "available_station_proxy",
            "education": "available_geodesic",
            "healthcare": "available_geodesic",
            "green_cover": "available_ndvi_and_osm_separate",
            "transit": "available_operational_only",
            "crime": "macro_context_only",
            "property_prices": "not_published_pending_licensing",
            "water": "unavailable",
            "power": "unavailable",
        },
    )


class LocalityService:
    """Business logic for canonical localities, overview, and comparison."""

    @staticmethod
    def get_locality_or_404(session: Session, locality_code: str) -> Locality:
        loc = LocalityRepository.get_by_code(session, locality_code.strip().lower())
        if loc is None:
            raise ResourceNotFoundError(f"Locality '{locality_code}' not found.")
        return loc

    @staticmethod
    def list_localities(session: Session) -> LocalityListResponse:
        rows = LocalityRepository.list_all(session)
        return LocalityListResponse(
            count=len(rows),
            localities=[_to_summary(loc) for loc in rows],
            disclosures=_GLOBAL_DISCLOSURES,
        )

    @staticmethod
    def get_locality_detail(session: Session, locality_code: str) -> LocalityDetailResponse:
        loc = LocalityService.get_locality_or_404(session, locality_code)
        counts = LocalityRepository.get_accessibility_counts(session, loc.id)
        summary = _to_summary(loc)
        return LocalityDetailResponse(
            **summary.model_dump(),
            coordinate_source=loc.coordinate_source,
            coordinate_verified_at=loc.coordinate_verified_at,
            available_domains=["aqi", "education", "healthcare", "green_cover", "transit", "crime", "market_benchmarks"],
            unavailable_domains={
                "water": "UNAVAILABLE - No locality-level supply reliability data in V1.",
                "power": "UNAVAILABLE - No locality-level outage archive in V1.",
                "property_prices_99acres": "SOURCE_NOT_CLEARED - Redistribution rights unverified.",
                "circle_rates": "DEFERRED - Scanned Hindi PDFs unextracted.",
            },
            accessibility_record_counts=counts,
        )

    @staticmethod
    def get_locality_overview(session: Session, locality_code: str) -> LocalityOverviewResponse:
        loc = LocalityService.get_locality_or_404(session, locality_code)
        aqi = IndicatorService.get_aqi(session, loc, limit=10, offset=0)
        edu = IndicatorService.get_schools(session, loc, radius_km=5.0, limit=5, offset=0)
        hc = IndicatorService.get_healthcare(session, loc, radius_km=5.0, limit=5, offset=0)
        gc = IndicatorService.get_green_cover(session, loc, limit=5, offset=0)
        tr = IndicatorService.get_transit(session, loc)
        fut = IndicatorService.get_future_infrastructure(session, loc)
        cr = IndicatorService.get_crime(session, loc, limit=5, offset=0)
        pr = IndicatorService.get_property_prices(session, loc)

        disclosures = list(_GLOBAL_DISCLOSURES)
        if loc.coordinate_confidence == "low":
            disclosures.insert(0, f"LOW GEOGRAPHIC CONFIDENCE: {loc.name} uses an OSM proxy point ({loc.coordinate_source}).")

        return LocalityOverviewResponse(
            locality=_to_summary(loc),
            aqi_context={
                "nearest_station": aqi.nearest_station.model_dump() if aqi.nearest_station else None,
                "latest_observations_sample": [o.model_dump() for o in aqi.observations[:5]],
                "geographic_resolution": "monitoring_station",
            },
            education_accessibility={
                "school_within_1km": edu.school_within_1km,
                "school_within_3km": edu.school_within_3km,
                "school_within_5km": edu.school_within_5km,
                "nearest_school_km": edu.nearest_school_km,
                "nearest_school_name": edu.nearest_school_name,
                "category_distribution": edu.category_distribution,
            },
            healthcare_accessibility={
                "category_summary": {k: v.model_dump() for k, v in hc.category_summary.items()},
            },
            green_cover={
                "satellite_vegetation_latest": gc.satellite_vegetation[0].model_dump() if gc.satellite_vegetation else None,
                "osm_green_spaces_within_1_5km_count": gc.osm_pagination.total,
            },
            operational_transit={
                "nearest_metro_station": tr.nearest_metro_station.model_dump() if tr.nearest_metro_station else None,
                "nearest_rrts_station": tr.nearest_rrts_station.model_dump() if tr.nearest_rrts_station else None,
                "nearest_expressway_km": tr.nearest_expressway_km,
                "nearest_elevated_road_km": tr.nearest_elevated_road_km,
                "proposed_infrastructure_excluded": tr.proposed_infrastructure_excluded,
            },
            crime_context={
                "context_scope": cr.context_scope,
                "total_records": cr.pagination.total,
                "sample": [o.model_dump() for o in cr.observations[:3]],
            },
            future_infrastructure_context={
                "proposed_projects_count": len(fut.projects),
                "excluded_from_current_score": True,
                "projects": [p.model_dump() for p in fut.projects],
            },
            property_market_context={
                "locality_prices_status": pr.locality_prices_status.value,
                "locality_prices_reason": pr.locality_prices_reason,
                "market_benchmarks_sample": [b.model_dump() for b in pr.market_benchmarks[:6]],
            },
            unavailable_indicators={
                "water_availability": MissingnessStatus.UNAVAILABLE,
                "power_reliability": MissingnessStatus.UNAVAILABLE,
                "locality_property_prices": pr.locality_prices_status,
            },
            disclosures=disclosures,
        )

    @staticmethod
    def compare_localities(session: Session, ids_csv: str) -> LocalityComparisonResponse:
        raw_codes = [c.strip().lower() for c in ids_csv.split(",") if c.strip()]
        # Deduplicate while preserving order
        codes = list(dict.fromkeys(raw_codes))
        if not codes:
            raise InvalidParameterError("Query parameter 'ids' must include at least one locality code.")
        if len(codes) > 5:
            raise InvalidParameterError("Cannot compare more than 5 localities in one request.")

        overviews = [LocalityService.get_locality_overview(session, code) for code in codes]
        return LocalityComparisonResponse(
            requested_ids=codes,
            localities=overviews,
            disclosures=[
                *_GLOBAL_DISCLOSURES,
                "Comparison returns raw validated indicators without arbitrary composite rankings or winners.",
            ],
        )
