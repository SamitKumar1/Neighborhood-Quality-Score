"""Repositories for AQI, Education, Healthcare, Green Cover, Transit, Crime, and Prices."""

from datetime import date
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session, aliased

from app.models.core import Locality, SourceDataset
from app.services.publication_policy import PUBLIC_ELIGIBILITY_VALUES
from app.models.indicators import (
    AqiObservation,
    AqiStation,
    CrimeObservation,
    EducationFacility,
    GreenCoverObservation,
    GreenSpace,
    HealthcareFacility,
    LocalityAccessibility,
    MarketBenchmark,
    TransitInfrastructure,
)
from app.models.infrastructure import InfrastructureProject, ProjectLocalityImpact


class IndicatorRepository:
    """Database queries for all validated indicator domains."""

    @staticmethod
    def get_aqi_station_associations(session: Session, locality_id) -> list[dict[str, Any]]:
        rows = session.execute(
            select(AqiStation, LocalityAccessibility.distance_km, SourceDataset.dataset_code)
            .join(LocalityAccessibility, LocalityAccessibility.aqi_station_id == AqiStation.id)
            .join(SourceDataset, AqiStation.source_dataset_id == SourceDataset.id)
            .where(
                LocalityAccessibility.locality_id == locality_id,
                LocalityAccessibility.target_entity_type == "aqi_station",
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()
        return [
            {
                "station": stn,
                "distance_km": float(dist),
                "dataset_code": ds_code,
            }
            for stn, dist, ds_code in rows
        ]

    @staticmethod
    def get_aqi_observations(
        session: Session,
        station_id,
        pollutant: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[tuple[AqiObservation, str]], int]:
        # V1 methodology: only 5 24H pollutants (exclude CO/O3 24H means from V1 AQI)
        v1_pollutants = ("PM2.5", "PM10", "NO2", "SO2", "NH3")
        filters = [
            AqiObservation.station_id == station_id,
            AqiObservation.pollutant_code.in_(v1_pollutants),
        ]
        if pollutant:
            filters.append(AqiObservation.pollutant_code == pollutant.upper())
        if start_date:
            filters.append(AqiObservation.observed_date >= start_date)
        if end_date:
            filters.append(AqiObservation.observed_date <= end_date)

        total = session.execute(
            select(func.count()).select_from(AqiObservation).where(*filters)
        ).scalar_one()

        rows = session.execute(
            select(AqiObservation, SourceDataset.dataset_code)
            .join(SourceDataset, AqiObservation.source_dataset_id == SourceDataset.id)
            .where(*filters)
            .order_by(AqiObservation.observed_date.desc(), AqiObservation.pollutant_code.asc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total)

    @staticmethod
    def get_education_facilities(
        session: Session,
        locality_id,
        radius_km: float = 5.0,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], dict[str, Any], int]:
        all_rows = session.execute(
            select(EducationFacility, LocalityAccessibility.distance_km, SourceDataset.dataset_code)
            .join(LocalityAccessibility, LocalityAccessibility.education_facility_id == EducationFacility.id)
            .join(SourceDataset, EducationFacility.source_dataset_id == SourceDataset.id)
            .where(
                LocalityAccessibility.locality_id == locality_id,
                LocalityAccessibility.target_entity_type == "education_facility",
                LocalityAccessibility.distance_km <= radius_km,
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()

        schools = [(f, float(d), ds) for f, d, ds in all_rows if f.facility_type == "school"]
        cat_dist: dict[str, int] = {}
        for f, _, _ in all_rows:
            cat_dist[f.facility_type] = cat_dist.get(f.facility_type, 0) + 1

        summary = {
            "school_within_1km": sum(1 for _, d, _ in schools if d <= 1.0),
            "school_within_3km": sum(1 for _, d, _ in schools if d <= 3.0),
            "school_within_5km": sum(1 for _, d, _ in schools if d <= 5.0),
            "nearest_school_km": round(schools[0][1], 3) if schools else None,
            "nearest_school_name": (schools[0][0].name or schools[0][0].facility_code) if schools else None,
            "category_distribution": cat_dist,
        }

        filtered = [
            {"facility": f, "distance_km": float(d), "dataset_code": ds}
            for f, d, ds in all_rows
            if not category or f.facility_type == category.lower()
        ]
        total = len(filtered)
        return filtered[offset : offset + limit], summary, total

    @staticmethod
    def get_healthcare_facilities(
        session: Session,
        locality_id,
        radius_km: float = 5.0,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], dict[str, Any], int]:
        all_rows = session.execute(
            select(HealthcareFacility, LocalityAccessibility.distance_km, SourceDataset.dataset_code)
            .join(LocalityAccessibility, LocalityAccessibility.healthcare_facility_id == HealthcareFacility.id)
            .join(SourceDataset, HealthcareFacility.source_dataset_id == SourceDataset.id)
            .where(
                LocalityAccessibility.locality_id == locality_id,
                LocalityAccessibility.target_entity_type == "healthcare_facility",
                LocalityAccessibility.distance_km <= radius_km,
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()

        by_cat: dict[str, dict[str, Any]] = {}
        for cat_name in ("hospital", "clinic", "pharmacy", "doctors", "centre", "dentist", "diagnostic_laboratory", "other"):
            cat_items = [(f, float(d)) for f, d, _ in all_rows if f.facility_category == cat_name]
            if cat_items or cat_name in ("hospital", "clinic", "pharmacy"):
                by_cat[cat_name] = {
                    "within_1km": sum(1 for _, d in cat_items if d <= 1.0),
                    "within_3km": sum(1 for _, d in cat_items if d <= 3.0),
                    "within_5km": sum(1 for _, d in cat_items if d <= 5.0),
                    "nearest_km": round(cat_items[0][1], 3) if cat_items else None,
                    "nearest_name": (cat_items[0][0].name or cat_items[0][0].facility_code) if cat_items else None,
                }

        filtered = [
            {"facility": f, "distance_km": float(d), "dataset_code": ds}
            for f, d, ds in all_rows
            if not category or f.facility_category == category.lower()
        ]
        total = len(filtered)
        return filtered[offset : offset + limit], by_cat, total

    @staticmethod
    def get_green_cover_data(
        session: Session,
        locality_id,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[tuple[GreenCoverObservation, str]], list[dict[str, Any]], int]:
        ndvi_filters = [GreenCoverObservation.locality_id == locality_id]
        if start_date:
            ndvi_filters.append(GreenCoverObservation.acquisition_date >= start_date)
        if end_date:
            ndvi_filters.append(GreenCoverObservation.acquisition_date <= end_date)

        ndvi_rows = session.execute(
            select(GreenCoverObservation, SourceDataset.dataset_code)
            .join(SourceDataset, GreenCoverObservation.source_dataset_id == SourceDataset.id)
            .where(*ndvi_filters)
            .order_by(GreenCoverObservation.acquisition_date.desc())
        ).all()

        gs_all = session.execute(
            select(
                GreenSpace,
                LocalityAccessibility.distance_km,
                SourceDataset.dataset_code,
                func.ST_GeometryType(GreenSpace.geom).label("geom_type"),
                func.ST_AsGeoJSON(GreenSpace.geom).label("geojson"),
            )
            .join(LocalityAccessibility, LocalityAccessibility.green_space_id == GreenSpace.id)
            .join(SourceDataset, GreenSpace.source_dataset_id == SourceDataset.id)
            .where(
                LocalityAccessibility.locality_id == locality_id,
                LocalityAccessibility.target_entity_type == "green_space",
                LocalityAccessibility.distance_km <= 1.5,
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()

        gs_list = [
            {
                "space": gs,
                "distance_km": float(dist),
                "dataset_code": ds_code,
                "geom_type": geom_type,
                "geojson": geojson,
            }
            for gs, dist, ds_code, geom_type, geojson in gs_all
        ]
        return list(ndvi_rows), gs_list[offset : offset + limit], len(gs_list)

    @staticmethod
    def get_operational_transit(
        session: Session,
        locality_id,
        infrastructure_type: str | None = None,
    ) -> list[dict[str, Any]]:
        filters = [
            LocalityAccessibility.locality_id == locality_id,
            LocalityAccessibility.target_entity_type == "transit_infrastructure",
            TransitInfrastructure.operational_status.in_(("operational", "completed")),
        ]
        if infrastructure_type:
            filters.append(TransitInfrastructure.infra_type == infrastructure_type.lower())

        rows = session.execute(
            select(
                TransitInfrastructure,
                LocalityAccessibility.distance_km,
                SourceDataset.dataset_code,
                func.ST_AsGeoJSON(TransitInfrastructure.geom).label("geojson"),
            )
            .join(LocalityAccessibility, LocalityAccessibility.transit_infrastructure_id == TransitInfrastructure.id)
            .join(SourceDataset, TransitInfrastructure.source_dataset_id == SourceDataset.id)
            .where(*filters)
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()
        return [
            {"infra": inf, "distance_km": float(dist), "dataset_code": ds_code, "geojson": geojson}
            for inf, dist, ds_code, geojson in rows
        ]

    @staticmethod
    def get_future_infrastructure(session: Session, locality_id) -> list[dict[str, Any]]:
        ImpactSourceDataset = aliased(SourceDataset)
        rows = session.execute(
            select(
                InfrastructureProject,
                ProjectLocalityImpact,
                SourceDataset.dataset_code,
                ImpactSourceDataset.dataset_code.label("impact_dataset_code"),
            )
            .join(ProjectLocalityImpact, ProjectLocalityImpact.project_id == InfrastructureProject.id)
            .join(SourceDataset, InfrastructureProject.source_dataset_id == SourceDataset.id)
            .join(ImpactSourceDataset, ProjectLocalityImpact.source_dataset_id == ImpactSourceDataset.id)
            .where(
                ProjectLocalityImpact.locality_id == locality_id,
                InfrastructureProject.status != "operational",
                SourceDataset.publication_eligibility.in_(PUBLIC_ELIGIBILITY_VALUES),
                ImpactSourceDataset.publication_eligibility.in_(PUBLIC_ELIGIBILITY_VALUES),
            )
            .order_by(InfrastructureProject.project_code.asc())
        ).all()
        return [
            {
                "project": p,
                "impact": imp,
                "dataset_code": ds_code,
                "impact_dataset_code": imp_ds_code,
            }
            for p, imp, ds_code, imp_ds_code in rows
        ]

    @staticmethod
    def get_future_infrastructure_registry(
        session: Session,
        status: str | None = None,
        include_operational: bool = False,
    ) -> list[dict[str, Any]]:
        ImpactSourceDataset = aliased(SourceDataset)
        filters = [SourceDataset.publication_eligibility.in_(PUBLIC_ELIGIBILITY_VALUES)]
        if status:
            filters.append(InfrastructureProject.status == status.lower())
        elif not include_operational:
            filters.append(InfrastructureProject.status != "operational")

        proj_rows = session.execute(
            select(InfrastructureProject, SourceDataset.dataset_code)
            .join(SourceDataset, InfrastructureProject.source_dataset_id == SourceDataset.id)
            .where(*filters)
            .order_by(InfrastructureProject.project_code.asc())
        ).all()

        if not proj_rows:
            return []

        proj_ids = [p.id for p, _ in proj_rows]
        impact_rows = session.execute(
            select(
                ProjectLocalityImpact,
                Locality,
                ImpactSourceDataset.dataset_code.label("impact_dataset_code"),
            )
            .join(Locality, ProjectLocalityImpact.locality_id == Locality.id)
            .join(ImpactSourceDataset, ProjectLocalityImpact.source_dataset_id == ImpactSourceDataset.id)
            .where(ProjectLocalityImpact.project_id.in_(proj_ids))
            .order_by(Locality.name.asc())
        ).all()

        impacts_by_proj: dict[Any, list[dict[str, Any]]] = {}
        for imp, loc, imp_ds_code in impact_rows:
            impacts_by_proj.setdefault(imp.project_id, []).append(
                {
                    "impact": imp,
                    "locality": loc,
                    "impact_dataset_code": imp_ds_code,
                }
            )

        return [
            {
                "project": p,
                "dataset_code": ds_code,
                "associations": impacts_by_proj.get(p.id, []),
            }
            for p, ds_code in proj_rows
        ]

    @staticmethod
    def get_crime_context(
        session: Session,
        year: int | None = None,
        crime_category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[tuple[CrimeObservation, str]], int]:
        filters = [CrimeObservation.administrative_unit == "Ghaziabad"]
        if year is not None:
            filters.append(CrimeObservation.reporting_year == year)
        if crime_category:
            filters.append(CrimeObservation.crime_category.ilike(f"%{crime_category}%"))

        total = session.execute(
            select(func.count()).select_from(CrimeObservation).where(*filters)
        ).scalar_one()

        rows = session.execute(
            select(CrimeObservation, SourceDataset.dataset_code)
            .join(SourceDataset, CrimeObservation.source_dataset_id == SourceDataset.id)
            .where(*filters)
            .order_by(CrimeObservation.reporting_year.desc(), CrimeObservation.crime_category.asc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total)

    @staticmethod
    def get_public_locality_prices(session: Session, locality_id) -> list[dict[str, Any]]:
        """Query strictly the publication-gated public_property_price_observations PostgreSQL view."""
        rows = session.execute(
            text(
                """
                SELECT
                    observation_quarter, observation_period, is_partial_period,
                    price_per_sqft, property_category, area_basis, price_type,
                    original_record_id, data_quality_status, publication_eligibility
                FROM public_property_price_observations
                WHERE locality_id = :loc_id
                ORDER BY observation_quarter DESC
                """
            ),
            {"loc_id": locality_id},
        ).mappings().all()
        return [dict(r) for r in rows]

    @staticmethod
    def get_market_benchmarks(session: Session, limit: int = 250) -> list[tuple[MarketBenchmark, str]]:
        rows = session.execute(
            select(MarketBenchmark, SourceDataset.dataset_code)
            .join(SourceDataset, MarketBenchmark.source_dataset_id == SourceDataset.id)
            .where(SourceDataset.publication_eligibility.in_(PUBLIC_ELIGIBILITY_VALUES))
            .order_by(MarketBenchmark.observation_quarter.desc(), MarketBenchmark.geographic_area.asc())
            .limit(limit)
        ).all()
        return list(rows)
