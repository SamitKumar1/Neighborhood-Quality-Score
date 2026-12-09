import React, { useMemo } from 'react';
import { Link, useParams } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { DataTable } from '../../components/tables/DataTable';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { WaterAvailabilityCard } from '../water';
import { PowerReliabilityCard } from '../power';
import { confidenceToTone } from '../../utils/confidence';
import type { SourceDatasetOut } from '../../types/api';

export const LocalityReportPage: React.FC = () => {
  const { id = '' } = useParams<{ id: string }>();
  const { localities } = useLocalities();

  const { data, loading, error, refetch } = useApiQuery(
    async (signal) => {
      const [
        detail,
        overview,
        aqi,
        schools,
        healthcare,
        greenCover,
        transit,
        crime,
        futureInfra,
        propertyPrices,
        sources,
      ] = await Promise.all([
        apiClient.getLocalityDetail(id, signal),
        apiClient.getLocalityOverview(id, signal),
        apiClient.getLocalityAqi(id, { limit: 10 }, signal),
        apiClient.getLocalitySchools(id, { radius_km: 5, limit: 10 }, signal),
        apiClient.getLocalityHealthcare(id, { radius_km: 5, limit: 10 }, signal),
        apiClient.getLocalityGreenCover(id, { limit: 10 }, signal),
        apiClient.getLocalityTransit(id, undefined, signal),
        apiClient.getLocalityCrime(id, { limit: 10 }, signal),
        apiClient.getLocalityFutureInfrastructure(id, signal),
        apiClient.getLocalityPropertyPrices(id, signal),
        apiClient.getSources(signal),
      ]);
      return {
        detail,
        overview,
        aqi,
        schools,
        healthcare,
        greenCover,
        transit,
        crime,
        futureInfra,
        propertyPrices,
        sources,
      };
    },
    [id],
  );

  // Exclude non-public datasets from report export tables (e.g. 99acres gated dataset)
  const publicDatasets = useMemo<SourceDatasetOut[]>(() => {
    if (!data?.sources.datasets) return [];
    return data.sources.datasets.filter(
      (d) =>
        d.publication_eligibility === 'public' ||
        d.publication_eligibility === 'public_with_attribution',
    );
  }, [data]);

  if (loading) return <LoadingState message={`Compiling consolidated report for "${id}"…`} />;
  if (error || !data) {
    return (
      <div className="space-y-4">
        <ErrorState
          title={`Unable to Compile Report for "${id}"`}
          message={error || 'Locality data could not be retrieved.'}
          onRetry={refetch}
        />
        {localities.length > 0 && (
          <Card title="Available Canonical Pilot Localities">
            <div className="flex flex-wrap gap-2">
              {localities.map((l) => (
                <Link key={l.locality_code} to={`/report/${l.locality_code}`}>
                  <Button size="sm" variant="secondary">
                    {l.name}
                  </Button>
                </Link>
              ))}
            </div>
          </Card>
        )}
      </div>
    );
  }

  const {
    detail,
    overview,
    aqi,
    schools,
    healthcare,
    greenCover,
    transit,
    crime,
    futureInfra,
    propertyPrices,
  } = data;

  const hosp = healthcare.category_summary?.hospital;
  const clinic = healthcare.category_summary?.clinic;
  const pharm = healthcare.category_summary?.pharmacy;
  const latestNdvi = greenCover.satellite_vegetation[0];
  const nhbBenchmarks = propertyPrices.market_benchmarks.filter((b) => b.provider === 'NHB');
  const rbiBenchmarks = propertyPrices.market_benchmarks.filter((b) => b.provider === 'RBI');
  const latestNhbAssess = nhbBenchmarks.find((b) => b.index_name.includes('Assessment'));
  const latestNhbMarket = nhbBenchmarks.find((b) => b.index_name.includes('Market'));
  const latestRbi = rbiBenchmarks[0];

  const allLimitations = Array.from(
    new Set([
      ...overview.disclosures,
      ...aqi.metadata.limitations,
      ...schools.metadata.limitations,
      ...healthcare.metadata.limitations,
      ...greenCover.metadata.limitations,
      ...transit.metadata.limitations,
      ...crime.metadata.limitations,
      ...futureInfra.metadata.limitations,
      ...propertyPrices.metadata.limitations,
    ]),
  );

  return (
    <div className="space-y-6">
      {/* Top Action Bar (hidden when printing to PDF) */}
      <div className="no-print flex flex-wrap items-center justify-between gap-3 bg-white border border-slate-200 rounded-xl px-5 py-3.5">
        <div className="flex flex-wrap items-center gap-2">
          <Link to={`/locality/${detail.locality_code}`}>
            <Button size="sm" variant="secondary">
              ← Back to Profile
            </Button>
          </Link>
          <Link to="/methodology">
            <Button size="sm" variant="ghost">
              Full Methodology
            </Button>
          </Link>
        </div>
        <Button size="sm" variant="primary" onClick={() => window.print()}>
          Export / Print PDF Report
        </Button>
      </div>

      {/* Report Cover Banner */}
      <Card
        title={`Neighbourhood Evidence Report — ${detail.name}`}
        subtitle={`Canonical ID: ${detail.locality_code} • ${detail.city}, ${detail.district}, ${detail.state} • Generated directly from audited PostgreSQL/PostGIS APIs`}
        action={<Badge tone="unavailable">No Aggregate Score Approved</Badge>}
      >
        <p className="text-xs text-slate-600 leading-relaxed">
          This report consolidates all publication-eligible indicators, provenance metadata, geographic references, and limitations for <strong>{detail.name}</strong>. Restricted datasets (99acres asking prices) are excluded, missing indicators remain explicitly unavailable without zero-imputation, and no composite ranking or prediction score is generated.
        </p>
      </Card>

      {/* 1. Locality Overview */}
      <Card title="1. Locality Overview" className="print-break-inside-avoid">
        <dl className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
          <div>
            <dt className="text-slate-500 font-semibold">Locality Name</dt>
            <dd className="text-slate-900 font-medium mt-0.5">{detail.name}</dd>
          </div>
          <div>
            <dt className="text-slate-500 font-semibold">Canonical Code</dt>
            <dd className="font-mono text-slate-800 mt-0.5">{detail.locality_code}</dd>
          </div>
          <div>
            <dt className="text-slate-500 font-semibold">Administrative Region</dt>
            <dd className="text-slate-800 mt-0.5">
              {detail.city}, {detail.district}, {detail.state}
            </dd>
          </div>
          <div>
            <dt className="text-slate-500 font-semibold">Aggregate Quality Score</dt>
            <dd className="text-slate-700 mt-0.5">Deferred until Phase 5 methodology approval</dd>
          </div>
        </dl>
      </Card>

      {/* 2. Geographic Reference and Limitations */}
      <Card title="2. Geographic Reference & Limitations" className="print-break-inside-avoid">
        <div className="space-y-3 text-xs">
          <dl className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <div>
              <dt className="text-slate-500 font-semibold">Coordinates (WGS84)</dt>
              <dd className="font-mono text-slate-900 mt-0.5">
                {detail.latitude.toFixed(6)}, {detail.longitude.toFixed(6)}
              </dd>
            </div>
            <div>
              <dt className="text-slate-500 font-semibold">Coordinate Confidence</dt>
              <dd className="mt-0.5">
                <Badge tone={confidenceToTone(detail.coordinate_confidence)}>
                  {detail.coordinate_confidence.toUpperCase()} ({detail.reference_point_type})
                </Badge>
              </dd>
            </div>
            <div>
              <dt className="text-slate-500 font-semibold">Boundary Geometry</dt>
              <dd className="text-slate-800 mt-0.5">
                {detail.boundary_availability_status} (buffers used, not ward boundaries)
              </dd>
            </div>
            <div>
              <dt className="text-slate-500 font-semibold">Coordinate Source</dt>
              <dd className="text-slate-800 mt-0.5">
                {detail.coordinate_source} ({detail.coordinate_verified_at || 'Verified'})
              </dd>
            </div>
          </dl>
          {detail.limitations && (
            <DisclosureBanner
              title="Reference Point Disclosure"
              items={[detail.limitations]}
              tone={detail.coordinate_confidence === 'low' ? 'warning' : 'info'}
            />
          )}
        </div>
      </Card>

      {/* 3. Current Environmental Indicators (AQI) */}
      <Card title="3. Current Environmental Indicators (AQI)" className="print-break-inside-avoid">
        <div className="space-y-2 text-xs text-slate-700">
          <p>
            <strong>Nearest Monitoring Station:</strong>{' '}
            {aqi.nearest_station
              ? `${aqi.nearest_station.official_name} (${aqi.nearest_station.distance_km} km via ${aqi.nearest_station.distance_method}) — ${aqi.nearest_station.coverage_status}`
              : 'Unavailable'}
          </p>
          <p>
            <strong>Approved V1 Scope:</strong> PM2.5, PM10, NO2, SO2, NH3 (24H CPCB). CO/O3 daily means and Pb excluded. Station readings do not represent direct in-locality sensors.
          </p>
          {aqi.observations.length > 0 && (
            <p className="font-mono text-[11px] text-slate-600">
              Latest sample rows:{' '}
              {aqi.observations
                .slice(0, 5)
                .map((o) => `${o.pollutant_code}=${o.value ?? 'NULL'} ${o.unit} (${o.observed_date})`)
                .join(' • ')}
            </p>
          )}
        </div>
      </Card>

      {/* 4 & 5. Education & Healthcare */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 print-break-inside-avoid">
        <Card title="4. Education Accessibility (Geodesic)">
          <div className="space-y-1.5 text-xs text-slate-700">
            <p>
              <strong>Schools only:</strong> 1 km: <b>{schools.school_within_1km}</b> • 3 km:{' '}
              <b>{schools.school_within_3km}</b> • 5 km: <b>{schools.school_within_5km}</b>
            </p>
            <p>
              <strong>Nearest School:</strong>{' '}
              {schools.nearest_school_km != null
                ? `${schools.nearest_school_name} (${schools.nearest_school_km} km)`
                : 'None mapped within 5 km'}
            </p>
            <p className="text-[11px] text-slate-500">
              All OSM categories (separate):{' '}
              {Object.entries(schools.category_distribution)
                .map(([k, v]) => `${k}: ${v}`)
                .join(', ')}
            </p>
          </div>
        </Card>

        <Card title="5. Healthcare Accessibility (Categories Separate)">
          <div className="space-y-1.5 text-xs text-slate-700">
            <p>
              <strong>Hospitals (5 km):</strong> <b>{hosp?.within_5km ?? 0}</b>{' '}
              (Nearest: {hosp?.nearest_km != null ? `${hosp.nearest_name} (${hosp.nearest_km} km)` : 'None'})
            </p>
            <p>
              <strong>Clinics (5 km):</strong> <b>{clinic?.within_5km ?? 0}</b>{' '}
              (Nearest: {clinic?.nearest_km != null ? `${clinic.nearest_name} (${clinic.nearest_km} km)` : 'None'})
            </p>
            <p>
              <strong>Pharmacies (5 km):</strong> <b>{pharm?.within_5km ?? 0}</b>
            </p>
          </div>
        </Card>
      </div>

      {/* 6 & 7. Green Cover & Transit */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 print-break-inside-avoid">
        <Card title="6. Green Cover &amp; OSM Green Spaces (Separate)">
          <div className="space-y-1.5 text-xs text-slate-700">
            <p>
              <strong>Sentinel-2 10 m NDVI (1.5 km buffer):</strong>{' '}
              {latestNdvi
                ? `Veg > 0.20: ${latestNdvi.veg_pct_gt_0_20 ?? 'NULL'}% • Mean NDVI: ${latestNdvi.mean_ndvi ?? 'NULL'} (${latestNdvi.season_tag}, ${latestNdvi.acquisition_date}, Cloud: ${latestNdvi.cloud_pct ?? 'N/A'}%)`
                : 'Unavailable'}
            </p>
            <p>
              <strong>OSM Green Spaces (1.5 km):</strong>{' '}
              {greenCover.osm_pagination.total} mapped parks/gardens/spaces (© OpenStreetMap contributors ODbL)
            </p>
          </div>
        </Card>

        <Card title="7. Operational Transit (INFRA-01..07)">
          <div className="space-y-1.5 text-xs text-slate-700">
            <p>
              <strong>Nearest Metro:</strong>{' '}
              {transit.nearest_metro_station
                ? `${transit.nearest_metro_station.name} (${transit.nearest_metro_station.distance_km} km)`
                : '—'}
            </p>
            <p>
              <strong>Nearest RRTS:</strong>{' '}
              {transit.nearest_rrts_station
                ? `${transit.nearest_rrts_station.name} (${transit.nearest_rrts_station.distance_km} km)`
                : '—'}
            </p>
            <p>
              <strong>Roads:</strong> Expressway {transit.nearest_expressway_km ?? '—'} km • Elevated Rd{' '}
              {transit.nearest_elevated_road_km ?? '—'} km
            </p>
            <p className="text-[11px] text-slate-500">
              Excludes proposed: {transit.proposed_infrastructure_excluded.join(', ')}
            </p>
          </div>
        </Card>
      </div>

      {/* 8 & 9. Water & Power */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 print-break-inside-avoid">
        <div>
          <h3 className="text-xs font-bold text-slate-700 mb-2">
            8. Water Availability Status
          </h3>
          <WaterAvailabilityCard localityName={detail.name} />
        </div>
        <div>
          <h3 className="text-xs font-bold text-slate-700 mb-2">
            9. Power Reliability Status
          </h3>
          <PowerReliabilityCard localityName={detail.name} />
        </div>
      </div>

      {/* 10 & 11. Crime & Future Infrastructure */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 print-break-inside-avoid">
        <Card title="10. Crime Context (Macro Scope Only)">
          <div className="space-y-1.5 text-xs text-slate-700">
            <p>
              <strong>Scope:</strong> {crime.context_scope}
            </p>
            <p>
              <strong>Records:</strong> {crime.pagination.total} district/metro-city annual observations (2010–2022). Never interpreted as locality-level crime counts.
            </p>
          </div>
        </Card>

        <Card title="11. Future Infrastructure (Separate Lifecycle Register)">
          <div className="space-y-1.5 text-xs text-slate-700">
            <p>
              <strong>Proposed Projects Linked ({futureInfra.projects.length}):</strong>
            </p>
            <ul className="list-disc list-inside space-y-1 text-[11px]">
              {futureInfra.projects.map((p) => (
                <li key={p.project_code}>
                  <strong>{p.project_code}</strong> ({p.status}): {p.name} —{' '}
                  {p.distance_km != null ? `${p.distance_km} km` : 'Distance NULL (DPR pending)'}, Confidence:{' '}
                  {p.impact_confidence}
                </li>
              ))}
            </ul>
            <p className="text-[11px] text-slate-500">
              No Future Infrastructure Score computed; excluded from Current Quality Score.
            </p>
          </div>
        </Card>
      </div>

      {/* 12. Eligible Real-Estate Market Information */}
      <Card title="12. Eligible Real-Estate Market Information" className="print-break-inside-avoid">
        <div className="space-y-2 text-xs text-slate-700">
          <p>
            <strong>Locality Asking Prices:</strong>{' '}
            <Badge tone="unavailable">{propertyPrices.locality_prices_status}</Badge> —{' '}
            {propertyPrices.locality_prices_reason}
          </p>
          <p>
            <strong>NHB RESIDEX Ghaziabad (City-Level, 2017-18=100):</strong> Assessment{' '}
            {latestNhbAssess ? `${latestNhbAssess.index_value} (${latestNhbAssess.observation_quarter})` : '—'} • Market Survey{' '}
            {latestNhbMarket ? `${latestNhbMarket.index_value} (${latestNhbMarket.observation_quarter})` : '—'}
          </p>
          <p>
            <strong>RBI HPI Delhi (Delhi City-Level Context Only, 2010-11=100):</strong>{' '}
            {latestRbi ? `${latestRbi.index_value} (${latestRbi.observation_quarter})` : '—'}
          </p>
        </div>
      </Card>

      {/* 13. Data Coverage */}
      <Card title="13. Data Coverage & Record Counts" className="print-break-inside-avoid">
        <div className="space-y-3 text-xs">
          <div className="flex flex-wrap gap-1.5">
            {Object.entries(detail.data_availability).map(([dom, st]) => (
              <Badge key={dom} tone={st === 'available' ? 'high' : 'unavailable'}>
                {dom}: {st}
              </Badge>
            ))}
          </div>
          <div className="flex flex-wrap gap-3 text-[11px] text-slate-600">
            {Object.entries(detail.accessibility_record_counts).map(([k, cnt]) => (
              <span key={k}>
                <strong className="font-mono">{k}:</strong> {cnt} linked records
              </span>
            ))}
          </div>
        </div>
      </Card>

      {/* 14. Sources and Methodology (Public-Eligible Only) */}
      <Card
        title={`14. Sources & Attribution (${publicDatasets.length} Publication-Eligible Datasets)`}
        subtitle="Restricted / unlicensed datasets (e.g., 99acres) are omitted from report exports."
      >
        <DataTable<SourceDatasetOut>
          rowKey={(r) => r.dataset_code}
          rows={publicDatasets}
          columns={[
            { key: 'code', header: 'Dataset', render: (r) => <span className="font-mono">{r.dataset_code}</span> },
            { key: 'org', header: 'Source Organization', render: (r) => r.organization },
            { key: 'res', header: 'Resolution', render: (r) => r.geographic_resolution },
            { key: 'temp', header: 'Temporal Scope', render: (r) => r.temporal_coverage || '—' },
            { key: 'attr', header: 'Attribution / License', render: (r) => r.attribution_requirement || r.license_status },
          ]}
        />
      </Card>

      {/* 15. Important Limitations */}
      <Card title="15. Important Limitations & Policy Safeguards" className="print-break-inside-avoid">
        <ul className="list-disc list-inside space-y-1.5 text-xs text-slate-700 leading-relaxed">
          {allLimitations.map((lim, idx) => (
            <li key={idx}>{lim}</li>
          ))}
        </ul>
      </Card>
    </div>
  );
};
