"""Service layer for public-safe source metadata."""

from sqlalchemy.orm import Session

from app.repositories.source_repository import SourceRepository
from app.schemas.source import SourceDatasetOut, SourcesResponse


class SourceService:
    """Exposes dataset provenance and eligibility metadata without leaking restricted rows."""

    @staticmethod
    def list_sources(session: Session) -> SourcesResponse:
        rows = SourceRepository.list_datasets_with_sources(session)
        out = [
            SourceDatasetOut(
                dataset_code=ds.dataset_code,
                dataset_name=ds.name,
                source_name=src.name,
                organization=src.organization,
                source_category=src.source_category,
                description=ds.description,
                geographic_resolution=ds.geographic_resolution,
                temporal_coverage=ds.temporal_coverage,
                license_status=ds.license_status,
                attribution_requirement=src.attribution_text,
                scoring_eligibility=ds.scoring_eligibility,
                ml_eligibility=ds.ml_eligibility,
                ml_eligibility_reason=ds.ml_eligibility_reason,
                ml_eligibility_source=ds.ml_eligibility_source,
                publication_eligibility=ds.publication_eligibility,
                known_limitations=ds.description,
            )
            for ds, src in rows
        ]
        return SourcesResponse(
            count=len(out),
            datasets=out,
            disclosures=[
                "© OpenStreetMap contributors (ODbL) attribution required for OSM-derived datasets.",
                "Copernicus Sentinel-2 Data Terms apply to satellite NDVI datasets.",
                "99acres_asking_prices_v1 is marked gated_pending_licensing and excluded from public observation endpoints.",
            ],
        )
