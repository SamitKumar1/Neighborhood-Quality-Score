"""Database input retrieval module for Current Neighbourhood Quality scoring."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.core import Locality, SourceDataset
from app.models.indicators import (
    AqiObservation,
    AqiStation,
    EducationFacility,
    GreenCoverObservation,
    HealthcareFacility,
    LocalityAccessibility,
    TransitInfrastructure,
)
from app.scoring.contracts import (
    AqiDailyStationRow,
    AqiStationCandidate,
    FacilityDistanceItem,
    LocalityInputBundle,
    NdviInputRecord,
)


class ScoringInputRetriever:
    """Retrieves verified, non-imputed raw inputs from PostgreSQL/PostGIS per locality."""

    @staticmethod
    def fetch_all_localities(session: Session) -> list[Locality]:
        return list(session.execute(select(Locality).order_by(Locality.name)).scalars().all())

    @staticmethod
    def fetch_locality_by_code(session: Session, locality_code: str) -> Locality | None:
        return session.execute(
            select(Locality).where(Locality.locality_code == locality_code.strip().lower())
        ).scalar_one_or_none()

    @staticmethod
    def build_bundle(
        session: Session,
        loc: Locality,
        score_as_of_date: date,
    ) -> LocalityInputBundle:
        """Assemble raw inputs for one locality without applying scoring math or imputation."""
        # 1. AQI station associations ordered by geodesic distance
        stn_rows = session.execute(
            select(AqiStation, LocalityAccessibility.distance_km, SourceDataset.dataset_code)
            .join(LocalityAccessibility, LocalityAccessibility.aqi_station_id == AqiStation.id)
            .join(SourceDataset, SourceDataset.id == AqiStation.source_dataset_id)
            .where(
                LocalityAccessibility.locality_id == loc.id,
                LocalityAccessibility.target_entity_type == "aqi_station",
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()

        aqi_candidates: list[AqiStationCandidate] = []
        # Fetch observations for the top 3 nearest stations (supports nearest + S4 fallback)
        for stn, dist_km, stn_ds_code in stn_rows[:3]:
            obs_rows = session.execute(
                select(AqiObservation, SourceDataset.dataset_code)
                .join(SourceDataset, SourceDataset.id == AqiObservation.source_dataset_id)
                .where(
                    AqiObservation.station_id == stn.id,
                    SourceDataset.dataset_code == "cpcb_historical_24h_v1",
                    AqiObservation.observed_date <= score_as_of_date,
                )
                .order_by(AqiObservation.observed_date.asc())
            ).all()
            aqi_candidates.append(
                AqiStationCandidate(
                    station_code=stn.station_code,
                    official_name=stn.official_name,
                    location_name=stn.location_name,
                    distance_km=float(dist_km),
                    dataset_code=stn_ds_code,
                    observations=[
                        AqiDailyStationRow(
                            observed_date=obs.observed_date,
                            pollutant_code=obs.pollutant_code,
                            value=float(obs.value) if obs.value is not None else None,
                            unit=obs.unit,
                            averaging_period=obs.averaging_period,
                        )
                        for obs, _ in obs_rows
                    ],
                )
            )

        # 2. Sentinel-2 NDVI observations
        ndvi_rows = session.execute(
            select(GreenCoverObservation, SourceDataset.dataset_code)
            .join(SourceDataset, SourceDataset.id == GreenCoverObservation.source_dataset_id)
            .where(
                GreenCoverObservation.locality_id == loc.id,
                GreenCoverObservation.acquisition_date <= score_as_of_date,
            )
            .order_by(GreenCoverObservation.acquisition_date.desc())
        ).all()
        ndvi_records = [
            NdviInputRecord(
                season_tag=row.season_tag,
                observation_period=row.observation_period,
                acquisition_date=row.acquisition_date,
                buffer_km=float(row.buffer_km),
                veg_pct_gt_0_20=float(row.veg_pct_gt_0_20) if row.veg_pct_gt_0_20 is not None else None,
                mean_ndvi=float(row.mean_ndvi) if row.mean_ndvi is not None else None,
                dense_veg_pct_gt_0_30=(
                    float(row.dense_veg_pct_gt_0_30) if row.dense_veg_pct_gt_0_30 is not None else None
                ),
                processing_baseline=row.processing_baseline,
                cloud_pct=float(row.cloud_pct) if row.cloud_pct is not None else None,
                scene_id=row.scene_id,
                dataset_code=ds_code,
            )
            for row, ds_code in ndvi_rows
        ]

        # 3. Education facilities distances
        edu_rows = session.execute(
            select(EducationFacility, LocalityAccessibility.distance_km, SourceDataset.dataset_code)
            .join(LocalityAccessibility, LocalityAccessibility.education_facility_id == EducationFacility.id)
            .join(SourceDataset, SourceDataset.id == EducationFacility.source_dataset_id)
            .where(
                LocalityAccessibility.locality_id == loc.id,
                LocalityAccessibility.target_entity_type == "education_facility",
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()
        edu_items = [
            FacilityDistanceItem(
                code=f.facility_code,
                name=f.name,
                category=f.facility_type,
                distance_km=float(d),
                dataset_code=ds_code,
            )
            for f, d, ds_code in edu_rows
        ]

        # 4. Healthcare facilities distances
        hc_rows = session.execute(
            select(HealthcareFacility, LocalityAccessibility.distance_km, SourceDataset.dataset_code)
            .join(LocalityAccessibility, LocalityAccessibility.healthcare_facility_id == HealthcareFacility.id)
            .join(SourceDataset, SourceDataset.id == HealthcareFacility.source_dataset_id)
            .where(
                LocalityAccessibility.locality_id == loc.id,
                LocalityAccessibility.target_entity_type == "healthcare_facility",
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()
        hc_items = [
            FacilityDistanceItem(
                code=f.facility_code,
                name=f.name,
                category=f.facility_category,
                distance_km=float(d),
                dataset_code=ds_code,
            )
            for f, d, ds_code in hc_rows
        ]

        # 5. Operational transit distances
        tr_rows = session.execute(
            select(TransitInfrastructure, LocalityAccessibility.distance_km, SourceDataset.dataset_code)
            .join(LocalityAccessibility, LocalityAccessibility.transit_infrastructure_id == TransitInfrastructure.id)
            .join(SourceDataset, SourceDataset.id == TransitInfrastructure.source_dataset_id)
            .where(
                LocalityAccessibility.locality_id == loc.id,
                LocalityAccessibility.target_entity_type == "transit_infrastructure",
            )
            .order_by(LocalityAccessibility.distance_km.asc())
        ).all()
        tr_items = [
            FacilityDistanceItem(
                code=t.infra_code,
                name=t.name,
                category=t.infra_type,
                distance_km=float(d),
                operational_status=t.operational_status,
                dataset_code=ds_code,
            )
            for t, d, ds_code in tr_rows
        ]

        return LocalityInputBundle(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            latitude=float(loc.latitude),
            longitude=float(loc.longitude),
            coordinate_confidence=loc.coordinate_confidence,
            reference_point_type=loc.reference_point_type,
            boundary_availability_status=loc.boundary_availability_status,
            coordinate_source=loc.coordinate_source,
            score_as_of_date=score_as_of_date,
            aqi_stations=aqi_candidates,
            ndvi_observations=ndvi_records,
            education_distances=edu_items,
            healthcare_distances=hc_items,
            transit_distances=tr_items,
            excluded_context_notes={
                "water_availability": "SOURCE_UNAVAILABLE — Excluded from V1 denominator; Phase 4 placeholder retained.",
                "power_reliability": "SOURCE_UNAVAILABLE — Excluded from V1 denominator; Phase 4 placeholder retained.",
                "crime": "CONTEXTUAL_ONLY — District/Metro City aggregates never attributed to localities.",
                "property_prices": "NOT_APPLICABLE / RESTRICTED_PUBLICATION — Real-estate prices prohibited from scoring.",
                "future_infrastructure": "NOT_APPLICABLE — Proposed INFRA-08/09 excluded from Current Quality Score.",
            },
        )
