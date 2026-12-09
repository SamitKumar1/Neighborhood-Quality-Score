import React from 'react';
import { Link } from 'react-router-dom';
import type { LocalityOverviewResponse } from '../../types/api';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { IndicatorSummaryCard } from '../../components/indicators/IndicatorSummaryCard';
import { WaterAvailabilityCard } from '../water';
import { PowerReliabilityCard } from '../power';
import { confidenceToTone } from '../../utils/confidence';

interface LocalityOverviewDashboardProps {
  overview: LocalityOverviewResponse;
  onSelectTab: (tabId: string) => void;
}

export const LocalityOverviewDashboard: React.FC<LocalityOverviewDashboardProps> = ({
  overview,
  onSelectTab,
}) => {
  const {
    locality,
    aqi_context,
    education_accessibility,
    healthcare_accessibility,
    green_cover,
    operational_transit,
    crime_context,
    disclosures,
  } = overview;

  const availEntries = Object.entries(locality.data_availability);
  const availableCount = availEntries.filter(([, s]) => s.startsWith('available')).length;
  const macroCount = availEntries.filter(([, s]) => s === 'macro_context_only').length;

  const latestPm25 = aqi_context.latest_observations_sample.find(
    (o) => o.pollutant_code === 'PM2.5',
  );
  const latestNdvi = green_cover.satellite_vegetation_latest;
  const hosp = healthcare_accessibility.category_summary.hospital;
  const clinic = healthcare_accessibility.category_summary.clinic;
  const pharm = healthcare_accessibility.category_summary.pharmacy;
  const latestCrime = crime_context.sample[0];

  const { data: scoreData } = useApiQuery(
    (signal) => apiClient.getLocalityCurrentScore(locality.locality_code, signal),
    [locality.locality_code],
  );

  const stnDist = aqi_context.nearest_station?.distance_km ?? 0;
  const aqiWeak = stnDist > 5.0;

  return (
    <div className="space-y-6">
      <DisclosureBanner
        title="Evidence Transparency & Score Policy"
        items={disclosures}
        tone="info"
      />

      {scoreData && (
        <Card
          title={scoreData.display_label}
          subtitle={`${scoreData.weight_label} • Methodology ${scoreData.methodology_version} • score_as_of_date ${scoreData.score_as_of_date}`}
          action={
            <Badge tone={scoreData.publication_state === 'SCORE_AVAILABLE' ? 'high' : 'medium'}>
              {scoreData.publication_state}
            </Badge>
          }
        >
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 items-center text-xs">
            <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                Reference Score
              </p>
              <p className="text-3xl font-bold text-slate-900 tabular-nums mt-0.5">
                {scoreData.central_score ?? 'Suppressed'}
                {scoreData.central_score !== null && (
                  <span className="text-sm font-normal text-slate-500"> / 100</span>
                )}
              </p>
              <p className="text-xs font-semibold text-slate-700 mt-1">
                Sensitivity range: {scoreData.sensitivity_min}–{scoreData.sensitivity_max} ({scoreData.score_tier})
              </p>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Scenario range (not a statistical CI)
              </p>
            </div>

            <div className="md:col-span-2 space-y-2">
              <p className="text-xs text-slate-700 leading-relaxed">
                {scoreData.explanation.summary}
              </p>
              <p className="text-[11px] text-amber-800 bg-amber-50 border border-amber-200 rounded px-2.5 py-1.5">
                {scoreData.explanation.mandatory_scope_disclosure}
              </p>
            </div>

            <div className="space-y-2 text-right md:text-left">
              <p className="text-[11px] text-slate-600">
                Coverage: <b>{scoreData.coverage.available_domain_count}/{scoreData.coverage.total_v1_domains}</b> domains ({scoreData.coverage.domain_coverage_pct}%)
              </p>
              <Button size="sm" variant="primary" onClick={() => onSelectTab('quality-score')}>
                Inspect Score Breakdown →
              </Button>
            </div>
          </div>
        </Card>
      )}

      {/* A. Locality Header, Coverage & Freshness Summary */}
      <Card
        title="Current Neighbourhood Evidence Summary"
        subtitle="Phase 5 scoring weights are not yet finalized; indicators are presented individually without an arbitrary aggregate score."
      >
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Geographic Reference
            </p>
            <p className="font-mono text-slate-900 tabular-nums">
              {locality.latitude.toFixed(5)}, {locality.longitude.toFixed(5)}
            </p>
            <div className="flex flex-wrap gap-1.5 pt-1">
              <Badge tone={confidenceToTone(locality.coordinate_confidence)}>
                {locality.coordinate_confidence.toUpperCase()} Confidence
              </Badge>
              <Badge tone="neutral">{locality.reference_point_type}</Badge>
              <Badge tone="unavailable">
                Boundary: {locality.boundary_availability_status}
              </Badge>
            </div>
          </div>

          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Data Coverage
            </p>
            <p className="text-sm font-bold text-slate-900 tabular-nums">
              {availableCount} of {availEntries.length} spatial indicators active
            </p>
            <p className="text-[11px] text-slate-600">
              {macroCount} macro-only (Crime) • 2 unavailable (Water, Power) • 1 gated (99acres)
            </p>
          </div>

          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Latest Observed Freshness
            </p>
            <p className="text-[11px] text-slate-700">
              AQI: <b>{latestPm25?.observed_date ?? '—'}</b> • NDVI:{' '}
              <b>{latestNdvi?.acquisition_date ?? '—'}</b>
            </p>
            <p className="text-[11px] text-slate-700">
              OSM Snapshot: <b>2026-12-03..06</b> • Crime:{' '}
              <b>{latestCrime?.reporting_year ?? '2022'}</b>
            </p>
          </div>
        </div>

        {locality.limitations && (
          <p className="mt-3 text-[11px] text-slate-600 bg-slate-50 border border-slate-200 rounded-lg px-3 py-2">
            <b>Geographic Limitations:</b> {locality.limitations}
          </p>
        )}
      </Card>

      {/* B & C. Nine Separate Current Indicator Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
        {/* 1. Air Quality */}
        <IndicatorSummaryCard
          title="Air Quality (CPCB 5-Pollutant)"
          statusLabel={
            aqi_context.nearest_station?.coverage_status || 'Station Proxy'
          }
          statusTone={aqiWeak ? 'low' : 'medium'}
          primaryValue={
            latestPm25?.value != null ? latestPm25.value.toFixed(1) : 'NULL'
          }
          unit={latestPm25 ? `${latestPm25.unit} (PM2.5 24H)` : 'µg/m³'}
          secondaryDetails={[
            {
              label: 'Nearest Station',
              value: aqi_context.nearest_station?.location_name || '—',
            },
            {
              label: 'Station Distance',
              value: aqi_context.nearest_station
                ? `${aqi_context.nearest_station.distance_km} km`
                : '—',
            },
          ]}
          observationPeriod={latestPm25?.observed_date || '2021–2026'}
          source="CPCB CCR / UPPCB"
          geographicResolution={aqi_context.geographic_resolution}
          confidence={aqiWeak ? 'Weak (>5 km)' : locality.coordinate_confidence}
          coverage="5 verified 24H pollutants"
          limitations="Station-level reading (CO/O3 24H and Pb excluded); not a street-level sensor."
          action={
            <Button size="sm" variant="secondary" onClick={() => onSelectTab('aqi')}>
              Inspect AQI Time Series
            </Button>
          }
        />

        {/* 2. Education Accessibility */}
        <IndicatorSummaryCard
          title="Education Accessibility"
          statusLabel="Available (Geodesic)"
          statusTone="high"
          primaryValue={String(education_accessibility.school_within_5km)}
          unit="schools <= 5 km"
          secondaryDetails={[
            {
              label: '1 km / 3 km Counts',
              value: `${education_accessibility.school_within_1km} / ${education_accessibility.school_within_3km}`,
            },
            {
              label: 'Nearest School',
              value:
                education_accessibility.nearest_school_km != null
                  ? `${education_accessibility.nearest_school_km} km`
                  : '—',
            },
          ]}
          observationPeriod="2026-12-03 Snapshot"
          source="OpenStreetMap (ODbL)"
          geographicResolution="point (1/3/5 km buffer)"
          confidence={locality.coordinate_confidence}
          coverage={`${Object.keys(education_accessibility.category_distribution).length} categories separate`}
          limitations="Straight-line geodesic distance (not travel time); colleges kept separate from schools."
          action={
            <Button size="sm" variant="secondary" onClick={() => onSelectTab('schools')}>
              View Education Facilities
            </Button>
          }
        />

        {/* 3. Healthcare Accessibility */}
        <IndicatorSummaryCard
          title="Healthcare Accessibility"
          statusLabel="Available (Geodesic)"
          statusTone="high"
          primaryValue={String(hosp?.within_5km ?? 0)}
          unit="hospitals <= 5 km"
          secondaryDetails={[
            {
              label: 'Hospitals 1 / 3 km',
              value: `${hosp?.within_1km ?? 0} / ${hosp?.within_3km ?? 0}`,
            },
            {
              label: 'Clinics / Pharmacies (5 km)',
              value: `${clinic?.within_5km ?? 0} / ${pharm?.within_5km ?? 0}`,
            },
          ]}
          observationPeriod="2026-12-03 Snapshot"
          source="OpenStreetMap (ODbL)"
          geographicResolution="point (1/3/5 km buffer)"
          confidence={locality.coordinate_confidence}
          coverage="7+ categories separate"
          limitations="Hospitals, clinics, doctors, and pharmacies kept distinct; bed capacity unverified."
          action={
            <Button size="sm" variant="secondary" onClick={() => onSelectTab('healthcare')}>
              View Healthcare Breakdown
            </Button>
          }
        />

        {/* 4. Green Cover (Satellite NDVI) */}
        <IndicatorSummaryCard
          title="Green Cover (Satellite NDVI)"
          statusLabel="Available (10 m)"
          statusTone="high"
          primaryValue={
            latestNdvi?.veg_pct_gt_0_20 != null
              ? `${latestNdvi.veg_pct_gt_0_20.toFixed(1)}%`
              : 'NULL'
          }
          unit="NDVI > 0.20 (1.5 km)"
          secondaryDetails={[
            {
              label: 'Mean NDVI',
              value:
                latestNdvi?.mean_ndvi != null ? latestNdvi.mean_ndvi.toFixed(4) : '—',
            },
            {
              label: 'Dense (> 0.30)',
              value:
                latestNdvi?.dense_veg_pct_gt_0_30 != null
                  ? `${latestNdvi.dense_veg_pct_gt_0_30.toFixed(1)}%`
                  : '—',
            },
          ]}
          observationPeriod={latestNdvi?.acquisition_date || '—'}
          source={latestNdvi?.satellite_product || 'Copernicus Sentinel-2 L2A'}
          geographicResolution="1.5 km buffer (10 m)"
          confidence={locality.coordinate_confidence}
          coverage={`Cloud: ${latestNdvi?.cloud_pct ?? 0}%`}
          limitations="Measures total vegetation (incl. grass/cropland), not accessible public park area."
          action={
            <Button size="sm" variant="secondary" onClick={() => onSelectTab('green-cover')}>
              Inspect NDVI & Green Spaces
            </Button>
          }
        />

        {/* 5. Green Spaces (OSM Parks — Strictly Separate) */}
        <IndicatorSummaryCard
          title="Green Spaces (OSM Parks & Gardens)"
          statusLabel="Available (OSM)"
          statusTone="high"
          primaryValue={String(green_cover.osm_green_spaces_within_1_5km_count)}
          unit="mapped spaces <= 1.5 km"
          secondaryDetails={[
            { label: 'Analysis Radius', value: '1.5 km geodesic' },
            { label: 'Layer Separation', value: 'Distinct from NDVI' },
          ]}
          observationPeriod="2026-12-05 Snapshot"
          source="OpenStreetMap (ODbL)"
          geographicResolution="point_and_polygon"
          confidence={locality.coordinate_confidence}
          coverage="565 regional features"
          limitations="Public accessibility not verified for every mapped green feature; mapping completeness varies."
          action={
            <Link to={`/map?locality=${locality.locality_code}`}>
              <Button size="sm" variant="secondary">
                Inspect on Map
              </Button>
            </Link>
          }
        />

        {/* 6. Operational Transit */}
        <IndicatorSummaryCard
          title="Operational Transit Proximity"
          statusLabel="Verified (INFRA-01..07)"
          statusTone="high"
          primaryValue={
            operational_transit.nearest_metro_station
              ? `${operational_transit.nearest_metro_station.distance_km}`
              : '—'
          }
          unit="km to nearest Metro"
          secondaryDetails={[
            {
              label: 'Nearest Metro',
              value: operational_transit.nearest_metro_station?.name || '—',
            },
            {
              label: 'Nearest RRTS',
              value: operational_transit.nearest_rrts_station
                ? `${operational_transit.nearest_rrts_station.name} (${operational_transit.nearest_rrts_station.distance_km} km)`
                : '—',
            },
          ]}
          observationPeriod="2026-12-06 Verified"
          source="NCRTC / DMRC / GDA / NHAI + OSM"
          geographicResolution="point_and_linestring"
          confidence={locality.coordinate_confidence}
          coverage={`Excludes ${operational_transit.proposed_infrastructure_excluded.join(', ')}`}
          limitations="Straight-line distance only (not travel time); proposed INFRA-08/09 excluded."
          action={
            <Button size="sm" variant="secondary" onClick={() => onSelectTab('transit')}>
              View Operational Transit
            </Button>
          }
        />

        {/* 7. Crime Context */}
        <IndicatorSummaryCard
          title="Crime Context (Macro Only)"
          statusLabel="Macro Context Only"
          statusTone="info"
          primaryValue={
            latestCrime?.cases_count != null
              ? latestCrime.cases_count.toLocaleString()
              : '—'
          }
          unit={latestCrime ? `${latestCrime.unit} (${latestCrime.reporting_year})` : 'cases'}
          secondaryDetails={[
            {
              label: 'Geographic Scope',
              value: latestCrime
                ? `${latestCrime.administrative_unit} (${latestCrime.geographic_resolution})`
                : 'Ghaziabad',
            },
            {
              label: 'Authority',
              value: latestCrime?.reporting_authority || 'NCRB / UP SCRB',
            },
          ]}
          observationPeriod="2010–2022 Annual"
          source="NCRB & UP Police SCRB"
          geographicResolution="district_and_metro_city"
          confidence="Conditional (Macro)"
          coverage={`${crime_context.total_records} historical records`}
          limitations="District/metro-city context only; never represents locality-level crime counts."
          action={
            <Button size="sm" variant="secondary" onClick={() => onSelectTab('crime')}>
              View Macro Crime Series
            </Button>
          }
        />

        {/* 8. Water Availability (Explicit Unavailable Placeholder) */}
        <WaterAvailabilityCard localityName={locality.name} />

        {/* 9. Power Reliability (Explicit Unavailable Placeholder) */}
        <PowerReliabilityCard localityName={locality.name} />
      </div>
    </div>
  );
};
