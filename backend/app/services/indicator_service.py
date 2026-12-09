"""Service layer for all indicator endpoints with disclosure and publication enforcement."""

from datetime import date
import json

from sqlalchemy.orm import Session

from app.core.errors import InvalidParameterError
from app.models.core import Locality
from app.repositories.indicator_repository import IndicatorRepository
from app.schemas.common import IndicatorMetadata, MissingnessStatus, PaginationMeta, SourceRef
from app.schemas.indicators import (
    AqiObservationOut,
    AqiResponse,
    AqiStationAssociationOut,
    CrimeObservationOut,
    CrimeResponse,
    FacilityItemOut,
    FutureInfrastructureRegistryResponse,
    FutureInfrastructureResponse,
    FutureProjectLocalityAssociationOut,
    FutureProjectOut,
    FutureProjectRegistryItemOut,
    GreenCoverResponse,
    GreenSpaceOut,
    HealthcareCategorySummaryOut,
    HealthcareResponse,
    MarketBenchmarkOut,
    PropertyPricesResponse,
    SatelliteNdviOut,
    SchoolsResponse,
    TransitItemOut,
    TransitResponse,
)
from app.services.publication_policy import PublicationPolicy


def _aqi_coverage_label(dist_km: float) -> str:
    if dist_km <= 2.0:
        return "Reasonable coverage"
    if dist_km <= 3.0:
        return "Limited coverage"
    return "Poor coverage (>5 km gap)" if dist_km > 5.0 else "Poor coverage"


class IndicatorService:
    """Applies domain rules, missingness policies, and PublicationPolicy."""

    @staticmethod
    def get_aqi(
        session: Session,
        loc: Locality,
        pollutant: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> AqiResponse:
        if start_date and end_date and start_date > end_date:
            raise InvalidParameterError("start_date cannot be after end_date.")
        if pollutant and pollutant.upper() in {"CO", "O3", "OZONE"}:
            raise InvalidParameterError(
                "24H CO and Ozone daily means are excluded from V1 CPCB 8H AQI methodology."
            )

        assocs_raw = IndicatorRepository.get_aqi_station_associations(session, loc.id)
        assocs = [
            AqiStationAssociationOut(
                station_code=a["station"].station_code,
                official_name=a["station"].official_name,
                location_name=a["station"].location_name,
                latitude=float(a["station"].latitude),
                longitude=float(a["station"].longitude),
                distance_km=round(a["distance_km"], 3),
                coverage_status=_aqi_coverage_label(a["distance_km"]),
                dataset_code=a["dataset_code"],
            )
            for a in assocs_raw
        ]

        nearest = assocs[0] if assocs else None
        obs_out: list[AqiObservationOut] = []
        total = 0
        if assocs_raw:
            nearest_stn = assocs_raw[0]["station"]
            obs_rows, total = IndicatorRepository.get_aqi_observations(
                session,
                nearest_stn.id,
                pollutant=pollutant,
                start_date=start_date,
                end_date=end_date,
                limit=limit,
                offset=offset,
            )
            for obs, ds_code in obs_rows:
                val = float(obs.value) if obs.value is not None else None
                obs_out.append(
                    AqiObservationOut(
                        pollutant_code=obs.pollutant_code,
                        value=val,
                        unit=obs.unit,
                        averaging_period=obs.averaging_period,
                        observed_date=obs.observed_date,
                        observed_at=obs.observed_at,
                        validation_status=obs.validation_status,
                        missingness_status=(
                            MissingnessStatus.OBSERVED
                            if val is not None
                            else MissingnessStatus.NULL_UNAVAILABLE
                        ),
                        source_dataset_code=ds_code,
                        original_record_id=obs.original_record_id,
                    )
                )

        limitations = [
            "V1 AQI uses 5 verified 24H pollutants (PM2.5, PM10, NO2, SO2, NH3); CO/O3 24H and Pb are excluded.",
            "Measurements originate from the nearest CPCB monitoring station, not an in-locality sensor.",
        ]
        if nearest and nearest.distance_km > 5.0:
            limitations.append(
                f"WEAK COVERAGE: Nearest station ({nearest.location_name}) is {nearest.distance_km} km away (>5 km gap)."
            )
        if loc.coordinate_confidence == "low":
            limitations.append("LOW GEOGRAPHIC CONFIDENCE: Mohan Nagar uses an OSM metro-station proxy point.")

        return AqiResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            coordinate_confidence=loc.coordinate_confidence,
            nearest_station=nearest,
            station_associations=assocs,
            observations=obs_out,
            pagination=PaginationMeta(total=total, limit=limit, offset=offset),
            metadata=IndicatorMetadata(
                geographic_resolution="monitoring_station",
                validation_status="conditional",
                missingness_status=(
                    MissingnessStatus.OBSERVED if obs_out else MissingnessStatus.NULL_UNAVAILABLE
                ),
                limitations=limitations,
            ),
        )

    @staticmethod
    def get_schools(
        session: Session,
        loc: Locality,
        radius_km: float = 5.0,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> SchoolsResponse:
        rows, summary, total = IndicatorRepository.get_education_facilities(
            session, loc.id, radius_km=radius_km, category=category, limit=limit, offset=offset
        )
        items = [
            FacilityItemOut(
                facility_code=r["facility"].facility_code,
                name=r["facility"].name,
                category=r["facility"].facility_type,
                latitude=float(r["facility"].latitude),
                longitude=float(r["facility"].longitude),
                distance_km=round(r["distance_km"], 3),
                ownership=r["facility"].ownership,
                source=SourceRef(
                    name="OpenStreetMap",
                    dataset_code=r["dataset_code"],
                    attribution="© OpenStreetMap contributors (ODbL)",
                ),
                original_record_id=r["facility"].original_record_id,
                validation_status=r["facility"].data_quality_status,
            )
            for r in rows
        ]
        return SchoolsResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            coordinate_confidence=loc.coordinate_confidence,
            radius_km=radius_km,
            school_within_1km=summary["school_within_1km"],
            school_within_3km=summary["school_within_3km"],
            school_within_5km=summary["school_within_5km"],
            nearest_school_km=summary["nearest_school_km"],
            nearest_school_name=summary["nearest_school_name"],
            category_distribution=summary["category_distribution"],
            facilities=items,
            pagination=PaginationMeta(total=total, limit=limit, offset=offset),
            metadata=IndicatorMetadata(
                geographic_resolution="point",
                validation_status="conditional",
                missingness_status=MissingnessStatus.OBSERVED,
                limitations=[
                    "Straight-line WGS84 geodesic proximity from locality reference point (not road travel time or school quality).",
                    "Colleges, kindergartens, and universities are kept distinct from 'school' counts.",
                    "© OpenStreetMap contributors (ODbL)",
                ],
            ),
        )

    @staticmethod
    def get_healthcare(
        session: Session,
        loc: Locality,
        radius_km: float = 5.0,
        category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> HealthcareResponse:
        rows, by_cat, total = IndicatorRepository.get_healthcare_facilities(
            session, loc.id, radius_km=radius_km, category=category, limit=limit, offset=offset
        )
        items = [
            FacilityItemOut(
                facility_code=r["facility"].facility_code,
                name=r["facility"].name,
                category=r["facility"].facility_category,
                latitude=float(r["facility"].latitude),
                longitude=float(r["facility"].longitude),
                distance_km=round(r["distance_km"], 3),
                ownership=r["facility"].ownership,
                source=SourceRef(
                    name="OpenStreetMap",
                    dataset_code=r["dataset_code"],
                    attribution="© OpenStreetMap contributors (ODbL)",
                ),
                original_record_id=r["facility"].original_record_id,
                validation_status=r["facility"].data_quality_status,
            )
            for r in rows
        ]
        return HealthcareResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            coordinate_confidence=loc.coordinate_confidence,
            radius_km=radius_km,
            category_summary={k: HealthcareCategorySummaryOut(**v) for k, v in by_cat.items()},
            facilities=items,
            pagination=PaginationMeta(total=total, limit=limit, offset=offset),
            metadata=IndicatorMetadata(
                geographic_resolution="point",
                validation_status="conditional",
                missingness_status=MissingnessStatus.OBSERVED,
                limitations=[
                    "Healthcare categories (hospital, clinic, pharmacy, doctors, centre, dentist, diagnostic_laboratory) are kept strictly separate.",
                    "Straight-line WGS84 geodesic proximity only; does not measure bed capacity or emergency availability.",
                    "© OpenStreetMap contributors (ODbL)",
                ],
            ),
        )

    @staticmethod
    def get_green_cover(
        session: Session,
        loc: Locality,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> GreenCoverResponse:
        if start_date and end_date and start_date > end_date:
            raise InvalidParameterError("start_date cannot be after end_date.")
        ndvi_rows, gs_rows, gs_total = IndicatorRepository.get_green_cover_data(
            session, loc.id, start_date=start_date, end_date=end_date, limit=limit, offset=offset
        )
        sat_out = [
            SatelliteNdviOut(
                observation_period=n.observation_period,
                season_tag=n.season_tag,
                acquisition_date=n.acquisition_date,
                buffer_km=float(n.buffer_km),
                mean_ndvi=float(n.mean_ndvi) if n.mean_ndvi is not None else None,
                median_ndvi=float(n.median_ndvi) if n.median_ndvi is not None else None,
                veg_pct_gt_0_20=float(n.veg_pct_gt_0_20) if n.veg_pct_gt_0_20 is not None else None,
                dense_veg_pct_gt_0_30=float(n.dense_veg_pct_gt_0_30) if n.dense_veg_pct_gt_0_30 is not None else None,
                satellite_product=n.satellite_product,
                scene_id=n.scene_id,
                resolution_m=float(n.resolution_m),
                cloud_pct=float(n.cloud_pct) if n.cloud_pct is not None else None,
                processing_baseline=n.processing_baseline,
                source_dataset_code=ds_code,
            )
            for n, ds_code in ndvi_rows
        ]
        gs_out = [
            GreenSpaceOut(
                space_code=r["space"].space_code,
                name=r["space"].name,
                category=r["space"].green_space_category,
                geometry_type=r["geom_type"],
                distance_km=round(r["distance_km"], 3),
                geometry=json.loads(r["geojson"]) if r.get("geojson") else None,
                attribution=r["space"].attribution_text,
                source_dataset_code=r["dataset_code"],
                original_record_id=r["space"].original_record_id,
            )
            for r in gs_rows
        ]
        return GreenCoverResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            coordinate_confidence=loc.coordinate_confidence,
            satellite_vegetation=sat_out,
            osm_green_spaces=gs_out,
            osm_pagination=PaginationMeta(total=gs_total, limit=limit, offset=offset),
            metadata=IndicatorMetadata(
                geographic_resolution="1.5km_circular_buffer_and_osm_features",
                validation_status="conditional",
                missingness_status=MissingnessStatus.OBSERVED,
                limitations=[
                    "Satellite NDVI (total vegetation) and OSM parks/gardens are separate evidence layers; NDVI does not represent accessible public parkland.",
                    "Copernicus Sentinel-2 Data Terms & © OpenStreetMap contributors (ODbL).",
                ],
            ),
        )

    @staticmethod
    def get_transit(
        session: Session,
        loc: Locality,
        infrastructure_type: str | None = None,
    ) -> TransitResponse:
        rows = IndicatorRepository.get_operational_transit(
            session, loc.id, infrastructure_type=infrastructure_type
        )
        items = [
            TransitItemOut(
                infra_code=r["infra"].infra_code,
                name=r["infra"].name,
                infra_type=r["infra"].infra_type,
                operational_status=r["infra"].operational_status,
                distance_km=round(r["distance_km"], 3),
                geometry=json.loads(r["geojson"]) if r.get("geojson") else None,
                line_name=r["infra"].line_name,
                network=r["infra"].network,
                source_dataset_code=r["dataset_code"],
                original_record_id=r["infra"].original_record_id,
            )
            for r in rows
        ]
        metro = next((i for i in items if i.infra_type == "metro_station"), None)
        rrts = next((i for i in items if i.infra_type == "rrts_station"), None)
        dme = next((i for i in items if i.infra_type == "expressway"), None)
        elev = next((i for i in items if i.infra_type == "elevated_road"), None)

        return TransitResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            coordinate_confidence=loc.coordinate_confidence,
            nearest_metro_station=metro,
            nearest_rrts_station=rrts,
            nearest_expressway_km=dme.distance_km if dme else None,
            nearest_elevated_road_km=elev.distance_km if elev else None,
            operational_assets=items[:200],
            proposed_infrastructure_excluded=["INFRA-08", "INFRA-09"],
            metadata=IndicatorMetadata(
                geographic_resolution="point_and_linestring",
                validation_status="verified",
                missingness_status=MissingnessStatus.OBSERVED,
                limitations=[
                    "Straight-line WGS84 geodesic distance only (not walking, driving, or transit travel time).",
                    "Includes operational INFRA-01..07 only; proposed INFRA-08 and INFRA-09 are excluded.",
                    "© OpenStreetMap contributors (ODbL)",
                ],
            ),
        )

    @staticmethod
    def get_crime(
        session: Session,
        loc: Locality,
        year: int | None = None,
        crime_category: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> CrimeResponse:
        rows, total = IndicatorRepository.get_crime_context(
            session, year=year, crime_category=crime_category, limit=limit, offset=offset
        )
        obs = [
            CrimeObservationOut(
                administrative_unit=c.administrative_unit,
                geographic_resolution=c.geographic_resolution,
                reporting_year=c.reporting_year,
                reporting_authority=c.reporting_authority,
                crime_category=c.crime_category,
                cases_count=c.cases_count,
                rate_per_100k=float(c.rate_per_100k) if c.rate_per_100k is not None else None,
                source_dataset_code=ds_code,
                limitations=c.limitations,
            )
            for c, ds_code in rows
        ]
        return CrimeResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            observations=obs,
            pagination=PaginationMeta(total=total, limit=limit, offset=offset),
            metadata=IndicatorMetadata(
                geographic_resolution="district_and_metro_city",
                validation_status="conditional",
                missingness_status=MissingnessStatus.OBSERVED if obs else MissingnessStatus.NULL_UNAVAILABLE,
                limitations=[
                    "Macro context only (Ghaziabad District & Metro City); never represents locality-level crime counts.",
                    "2023-2024 NCRB district & 2017-2024 UP SCRB PDFs unavailable; IPC->BNS transition July 2024.",
                ],
            ),
        )

    @staticmethod
    def get_property_prices(session: Session, loc: Locality) -> PropertyPricesResponse:
        # Enforced through PublicationPolicy & public_property_price_observations PostgreSQL view
        eligible_datasets = PublicationPolicy.get_public_property_price_datasets(session)
        public_rows = IndicatorRepository.get_public_locality_prices(session, loc.id)
        benchmarks_raw = IndicatorRepository.get_market_benchmarks(session, limit=250)

        benchmarks = [
            MarketBenchmarkOut(
                provider=b.provider,
                index_name=b.index_name,
                geographic_area=b.geographic_area,
                geographic_resolution=b.geographic_resolution,
                index_type=b.index_type,
                base_year=b.base_year,
                observation_quarter=b.observation_quarter,
                index_value=float(b.index_value) if b.index_value is not None else None,
                source_dataset_code=ds_code,
            )
            for b, ds_code in benchmarks_raw
        ]

        if not eligible_datasets or not public_rows:
            status = MissingnessStatus.SOURCE_NOT_CLEARED
            reason = (
                "Locality-level asking-price observations (99acres) are withheld from public APIs "
                "because commercial redistribution rights remain unverified (INTERNAL_ONLY gate)."
            )
        else:
            status = MissingnessStatus.OBSERVED
            reason = "Publication-cleared locality price observations available."

        return PropertyPricesResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            locality_prices_status=status,
            locality_prices_reason=reason,
            eligible_locality_observations=public_rows if eligible_datasets else [],
            market_benchmarks=benchmarks,
            metadata=IndicatorMetadata(
                geographic_resolution="city_macro_benchmarks_only",
                validation_status="conditional",
                missingness_status=status,
                limitations=[
                    "99acres raw and derived locality metrics are excluded pending redistribution clearance.",
                    "NHB RESIDEX represents Ghaziabad city-level index (2017-18=100); RBI HPI represents Delhi city-level index (2010-11=100).",
                    "City-level indices are not locality-level asking or transaction prices.",
                ],
            ),
        )

    @staticmethod
    def get_future_infrastructure(session: Session, loc: Locality) -> FutureInfrastructureResponse:
        rows = IndicatorRepository.get_future_infrastructure(session, loc.id)
        projects = [
            FutureProjectOut(
                project_code=r["project"].project_code,
                name=r["project"].name,
                infrastructure_type=r["project"].infrastructure_type,
                status=r["project"].status,
                description=r["project"].description,
                announcement_date=r["project"].announcement_date,
                approval_date=r["project"].approval_date,
                construction_start_date=r["project"].construction_start_date,
                expected_operational_date=r["project"].expected_operational_date,
                actual_operational_date=r["project"].actual_operational_date,
                last_verified_at=r["project"].last_verified_at,
                distance_km=float(r["impact"].distance_km) if r["impact"].distance_km is not None else None,
                distance_method=r["impact"].distance_method,
                impact_type=r["impact"].impact_type,
                impact_confidence=r["impact"].impact_confidence,
                impact_description=r["impact"].impact_description,
                impact_verified_at=r["impact"].verified_at,
                impact_source_dataset_code=r["impact_dataset_code"],
                has_verified_geometry=False,
                excluded_from_current_score=True,
                source_url=r["project"].source_url,
                source_dataset_code=r["dataset_code"],
            )
            for r in rows
        ]
        return FutureInfrastructureResponse(
            locality_code=loc.locality_code,
            locality_name=loc.name,
            coordinate_confidence=loc.coordinate_confidence,
            projects=projects,
            metadata=IndicatorMetadata(
                geographic_resolution="corridor_project_pending_alignment",
                validation_status="conditional",
                missingness_status=MissingnessStatus.OBSERVED if projects else MissingnessStatus.NULL_UNAVAILABLE,
                limitations=[
                    "Proposed INFRA-08 and INFRA-09 await DPR sanction and lack verified corridor GIS geometry in V1.",
                    "Proposed projects are strictly excluded from Current Quality Score and operational transit outputs.",
                ],
            ),
        )

    @staticmethod
    def get_future_infrastructure_registry(
        session: Session,
        status: str | None = None,
        include_operational: bool = False,
    ) -> FutureInfrastructureRegistryResponse:
        rows = IndicatorRepository.get_future_infrastructure_registry(
            session, status=status, include_operational=include_operational
        )
        items = []
        for r in rows:
            proj = r["project"]
            assocs = [
                FutureProjectLocalityAssociationOut(
                    locality_code=a["locality"].locality_code,
                    locality_name=a["locality"].name,
                    coordinate_confidence=a["locality"].coordinate_confidence,
                    distance_km=float(a["impact"].distance_km)
                    if a["impact"].distance_km is not None
                    else None,
                    distance_method=a["impact"].distance_method,
                    impact_type=a["impact"].impact_type,
                    impact_confidence=a["impact"].impact_confidence,
                    impact_description=a["impact"].impact_description,
                    verified_at=a["impact"].verified_at,
                    source_dataset_code=a["impact_dataset_code"],
                )
                for a in r["associations"]
            ]
            items.append(
                FutureProjectRegistryItemOut(
                    project_code=proj.project_code,
                    name=proj.name,
                    infrastructure_type=proj.infrastructure_type,
                    status=proj.status,
                    description=proj.description,
                    announcement_date=proj.announcement_date,
                    approval_date=proj.approval_date,
                    construction_start_date=proj.construction_start_date,
                    expected_operational_date=proj.expected_operational_date,
                    actual_operational_date=proj.actual_operational_date,
                    last_verified_at=proj.last_verified_at,
                    source_url=proj.source_url,
                    source_dataset_code=r["dataset_code"],
                    has_verified_geometry=False,
                    excluded_from_current_score=proj.status != "operational",
                    associated_localities=assocs,
                )
            )
        return FutureInfrastructureRegistryResponse(
            count=len(items),
            include_operational=include_operational,
            projects=items,
            metadata=IndicatorMetadata(
                geographic_resolution="corridor_project_pending_alignment",
                validation_status="conditional",
                missingness_status=MissingnessStatus.OBSERVED if items else MissingnessStatus.NULL_UNAVAILABLE,
                limitations=[
                    "Proposed INFRA-08 and INFRA-09 await DPR sanction, lack verified corridor GIS geometry, and have NULL distances in project_locality_impact.",
                    "Proximity or project registration does not imply automatic locality benefit or an approved Future Infrastructure Score.",
                ],
            ),
        )
