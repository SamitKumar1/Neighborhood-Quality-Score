import React from 'react';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import type { LocalityOverviewResponse } from '../../types/api';
import { confidenceToTone } from '../../utils/confidence';

interface ComparisonMatrixTableProps {
  localities: LocalityOverviewResponse[];
}

interface ComparisonRowDef {
  category: string;
  scopeNote: string;
  comparable: boolean;
  renderCell: (ov: LocalityOverviewResponse) => React.ReactNode;
}

export const ComparisonMatrixTable: React.FC<ComparisonMatrixTableProps> = ({
  localities,
}) => {
  const rows: ComparisonRowDef[] = [
    {
      category: 'Geographic Reference & Confidence',
      scopeNote: 'Canonical V1 point registry (boundary unavailable)',
      comparable: false,
      renderCell: (ov) => (
        <div className="space-y-1">
          <Badge tone={confidenceToTone(ov.locality.coordinate_confidence)}>
            {ov.locality.coordinate_confidence.toUpperCase()} ({ov.locality.reference_point_type})
          </Badge>
          <p className="font-mono text-[11px] text-slate-500">
            {ov.locality.latitude.toFixed(4)}, {ov.locality.longitude.toFixed(4)}
          </p>
        </div>
      ),
    },
    {
      category: 'AQI Monitoring Coverage',
      scopeNote: 'monitoring_station • 5 V1 pollutants (24H) • Geodesic km',
      comparable: false,
      renderCell: (ov) => {
        const stn = ov.aqi_context.nearest_station;
        const sample = ov.aqi_context.latest_observations_sample[0];
        if (!stn) return <Badge tone="unavailable">Unavailable</Badge>;
        return (
          <div className="space-y-0.5">
            <p className="font-medium text-slate-800">{stn.official_name}</p>
            <p className="text-[11px] text-slate-600">
              {stn.distance_km} km • <strong>{stn.coverage_status}</strong>
            </p>
            {sample && (
              <p className="text-[11px] text-slate-500 font-mono">
                Sample ({sample.observed_date}): {sample.pollutant_code}{' '}
                {sample.value != null ? `${sample.value} ${sample.unit}` : 'NULL'}
              </p>
            )}
          </div>
        );
      },
    },
    {
      category: 'Education Accessibility (Schools Only)',
      scopeNote: 'OSM geodesic counts (1/3/5 km) • Colleges separate',
      comparable: true,
      renderCell: (ov) => {
        const ed = ov.education_accessibility;
        return (
          <div className="space-y-0.5">
            <p className="font-semibold text-slate-900 tabular-nums">
              5 km: {ed.school_within_5km} (1 km: {ed.school_within_1km}, 3 km: {ed.school_within_3km})
            </p>
            <p className="text-[11px] text-slate-600">
              Nearest: {ed.nearest_school_name || '—'}{' '}
              {ed.nearest_school_km != null ? `(${ed.nearest_school_km} km)` : ''}
            </p>
          </div>
        );
      },
    },
    {
      category: 'Healthcare: Hospitals (Separate)',
      scopeNote: 'OSM geodesic counts • Distinct from clinics',
      comparable: true,
      renderCell: (ov) => {
        const hosp = ov.healthcare_accessibility.category_summary?.hospital;
        if (!hosp) return <Badge tone="unavailable">Unavailable</Badge>;
        return (
          <div className="space-y-0.5">
            <p className="font-semibold text-slate-900 tabular-nums">
              5 km: {hosp.within_5km} (1 km: {hosp.within_1km}, 3 km: {hosp.within_3km})
            </p>
            <p className="text-[11px] text-slate-600">
              Nearest: {hosp.nearest_name || '—'}{' '}
              {hosp.nearest_km != null ? `(${hosp.nearest_km} km)` : ''}
            </p>
          </div>
        );
      },
    },
    {
      category: 'Healthcare: Clinics (Separate)',
      scopeNote: 'OSM geodesic counts • Distinct from hospitals',
      comparable: true,
      renderCell: (ov) => {
        const cl = ov.healthcare_accessibility.category_summary?.clinic;
        if (!cl) return <Badge tone="unavailable">Unavailable</Badge>;
        return (
          <div className="space-y-0.5">
            <p className="font-semibold text-slate-900 tabular-nums">
              5 km: {cl.within_5km} (1 km: {cl.within_1km}, 3 km: {cl.within_3km})
            </p>
            <p className="text-[11px] text-slate-600">
              Nearest: {cl.nearest_name || '—'}{' '}
              {cl.nearest_km != null ? `(${cl.nearest_km} km)` : ''}
            </p>
          </div>
        );
      },
    },
    {
      category: 'Green Cover (Sentinel-2 NDVI, 10 m)',
      scopeNote: '1.5 km buffer total spectral vegetation (not parkland)',
      comparable: true,
      renderCell: (ov) => {
        const ndvi = ov.green_cover.satellite_vegetation_latest;
        if (!ndvi) return <Badge tone="unavailable">Unavailable</Badge>;
        return (
          <div className="space-y-0.5">
            <p className="font-semibold text-slate-900 tabular-nums">
              Veg &gt; 0.20: {ndvi.veg_pct_gt_0_20 != null ? `${ndvi.veg_pct_gt_0_20.toFixed(1)}%` : 'NULL'}
            </p>
            <p className="text-[11px] text-slate-600">
              Mean NDVI: {ndvi.mean_ndvi != null ? ndvi.mean_ndvi.toFixed(4) : 'NULL'} ({ndvi.season_tag}, {ndvi.acquisition_date})
            </p>
          </div>
        );
      },
    },
    {
      category: 'OSM Green Spaces (Mapped Parks)',
      scopeNote: 'OSM parks/gardens within 1.5 km (separate from NDVI)',
      comparable: true,
      renderCell: (ov) => (
        <p className="font-semibold text-slate-900 tabular-nums">
          {ov.green_cover.osm_green_spaces_within_1_5km_count} mapped features
        </p>
      ),
    },
    {
      category: 'Operational Transit (INFRA-01..07)',
      scopeNote: 'Geodesic km (not travel time) • Excludes proposed INFRA-08/09',
      comparable: true,
      renderCell: (ov) => {
        const tr = ov.operational_transit;
        return (
          <div className="space-y-0.5 text-[11px]">
            <p>
              Metro:{' '}
              <strong>
                {tr.nearest_metro_station
                  ? `${tr.nearest_metro_station.name} (${tr.nearest_metro_station.distance_km} km)`
                  : '—'}
              </strong>
            </p>
            <p>
              RRTS:{' '}
              <strong>
                {tr.nearest_rrts_station
                  ? `${tr.nearest_rrts_station.name} (${tr.nearest_rrts_station.distance_km} km)`
                  : '—'}
              </strong>
            </p>
            <p className="text-slate-500">
              Expwy: {tr.nearest_expressway_km ?? '—'} km • Elev Rd:{' '}
              {tr.nearest_elevated_road_km ?? '—'} km
            </p>
          </div>
        );
      },
    },
    {
      category: 'Crime Context (Macro Scope)',
      scopeNote: 'Ghaziabad District & Metro City only (NON-COMPARABLE at locality level)',
      comparable: false,
      renderCell: (ov) => (
        <div className="space-y-1">
          <Badge tone="info">Macro Context Only</Badge>
          <p className="text-[11px] text-slate-600">
            {ov.crime_context.context_scope} ({ov.crime_context.total_records} records shared across district)
          </p>
        </div>
      ),
    },
    {
      category: 'Future Infrastructure (Proposed)',
      scopeNote: 'INFRA-08 & 09 pending DPR/geometry • Excluded from Current Score',
      comparable: false,
      renderCell: (ov) => {
        const fut = ov.future_infrastructure_context;
        if (!fut) return <Badge tone="unavailable">Unavailable</Badge>;
        return (
          <div className="space-y-1">
            <Badge tone="medium">{fut.proposed_projects_count} Proposed (Pending DPR)</Badge>
            <p className="text-[11px] text-slate-600">
              {fut.projects.map((p) => `${p.project_code} (${p.status})`).join(', ')}
            </p>
          </div>
        );
      },
    },
    {
      category: 'Water Availability',
      scopeNote: 'No verified historical locality telemetry in V1',
      comparable: false,
      renderCell: (ov) => (
        <Badge tone="unavailable">
          {ov.unavailable_indicators.water_availability || 'UNAVAILABLE'}
        </Badge>
      ),
    },
    {
      category: 'Power Reliability',
      scopeNote: 'No historical feeder outage logs in V1',
      comparable: false,
      renderCell: (ov) => (
        <Badge tone="unavailable">
          {ov.unavailable_indicators.power_reliability || 'UNAVAILABLE'}
        </Badge>
      ),
    },
    {
      category: 'Real Estate Market Context',
      scopeNote: '99acres gated (SOURCE_NOT_CLEARED) • NHB/RBI city indices macro only',
      comparable: false,
      renderCell: (ov) => {
        const pr = ov.property_market_context;
        return (
          <div className="space-y-1">
            <Badge tone="unavailable">{pr.locality_prices_status}</Badge>
            <p className="text-[11px] text-slate-500">
              Macro benchmarks only (NHB Ghaziabad / RBI Delhi)
            </p>
          </div>
        );
      },
    },
  ];

  return (
    <Card
      title="Side-by-Side Evidence Comparison Matrix"
      subtitle="All 11 domains displayed side-by-side with explicit comparability flags and missing-data preservation (never imputed as zero)."
    >
      <div className="overflow-x-auto border border-slate-200 rounded-lg">
        <table className="min-w-full divide-y divide-slate-200 text-xs">
          <thead className="bg-slate-50 text-slate-700 font-semibold">
            <tr>
              <th className="px-3.5 py-3 text-left min-w-[210px]">Indicator &amp; Scope</th>
              <th className="px-3 py-3 text-left min-w-[110px]">Comparability</th>
              {localities.map((ov) => (
                <th key={ov.locality.locality_code} className="px-3.5 py-3 text-left min-w-[190px]">
                  <span className="text-slate-900 font-bold">{ov.locality.name}</span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 bg-white">
            {rows.map((row) => (
              <tr key={row.category} className="align-top hover:bg-slate-50/60">
                <td className="px-3.5 py-3">
                  <p className="font-semibold text-slate-900">{row.category}</p>
                  <p className="text-[11px] text-slate-500 mt-0.5">{row.scopeNote}</p>
                </td>
                <td className="px-3.5 py-3">
                  <Badge tone={row.comparable ? 'high' : 'medium'}>
                    {row.comparable ? 'Comparable' : 'Caution / Macro'}
                  </Badge>
                </td>
                {localities.map((ov) => (
                  <td key={ov.locality.locality_code} className="px-3.5 py-3 text-slate-700">
                    {row.renderCell(ov)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
};
