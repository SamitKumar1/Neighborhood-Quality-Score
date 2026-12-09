import React from 'react';
import type {
  AqiResponse,
  FutureInfrastructureResponse,
  GreenCoverResponse,
  HealthcareResponse,
  SchoolsResponse,
  TransitResponse,
} from '../../types/api';
import { Card } from '../cards/Card';
import { Badge } from '../common/Badge';

interface AccessibilitySummaryPanelProps {
  localityName: string;
  schools: SchoolsResponse | null;
  healthcare: HealthcareResponse | null;
  transit: TransitResponse | null;
  aqi: AqiResponse | null;
  greenCover: GreenCoverResponse | null;
  futureInfra: FutureInfrastructureResponse | null;
}

export const AccessibilitySummaryPanel: React.FC<AccessibilitySummaryPanelProps> = ({
  localityName,
  schools,
  healthcare,
  transit,
  aqi,
  greenCover,
  futureInfra,
}) => {
  const hosp = healthcare?.category_summary?.hospital;
  const clinic = healthcare?.category_summary?.clinic;
  const latestNdvi = greenCover?.satellite_vegetation?.[0];

  return (
    <Card
      title={`Backend Accessibility & Spatial Summary — ${localityName}`}
      subtitle="All counts and distances are computed server-side via PostGIS WGS84 geodesic queries (straight-line proximity ≠ road travel time)."
    >
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-xs">
        <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1">
          <p className="font-semibold text-slate-900">Education (Schools Only)</p>
          <p className="text-slate-600 tabular-nums">
            1 km: <b>{schools?.school_within_1km ?? '—'}</b> • 3 km:{' '}
            <b>{schools?.school_within_3km ?? '—'}</b> • 5 km:{' '}
            <b>{schools?.school_within_5km ?? '—'}</b>
          </p>
          <p className="text-[11px] text-slate-500">
            Nearest: {schools?.nearest_school_name ?? '—'}{' '}
            {schools?.nearest_school_km != null ? `(${schools.nearest_school_km} km)` : ''}
          </p>
        </div>

        <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1">
          <p className="font-semibold text-slate-900">Hospitals (Distinct)</p>
          <p className="text-slate-600 tabular-nums">
            1 km: <b>{hosp?.within_1km ?? '—'}</b> • 3 km:{' '}
            <b>{hosp?.within_3km ?? '—'}</b> • 5 km:{' '}
            <b>{hosp?.within_5km ?? '—'}</b>
          </p>
          <p className="text-[11px] text-slate-500">
            Nearest: {hosp?.nearest_name ?? '—'}{' '}
            {hosp?.nearest_km != null ? `(${hosp.nearest_km} km)` : ''}
          </p>
        </div>

        <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1">
          <p className="font-semibold text-slate-900">Clinics (Separate Category)</p>
          <p className="text-slate-600 tabular-nums">
            1 km: <b>{clinic?.within_1km ?? '—'}</b> • 3 km:{' '}
            <b>{clinic?.within_3km ?? '—'}</b> • 5 km:{' '}
            <b>{clinic?.within_5km ?? '—'}</b>
          </p>
          <p className="text-[11px] text-slate-500">
            Nearest: {clinic?.nearest_name ?? '—'}{' '}
            {clinic?.nearest_km != null ? `(${clinic.nearest_km} km)` : ''}
          </p>
        </div>

        <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-1">
          <p className="font-semibold text-slate-900">Operational Transit & AQI</p>
          <p className="text-[11px] text-slate-600">
            Metro: <b>{transit?.nearest_metro_station?.name ?? '—'}</b>{' '}
            {transit?.nearest_metro_station ? `(${transit.nearest_metro_station.distance_km} km)` : ''}
          </p>
          <p className="text-[11px] text-slate-600">
            RRTS: <b>{transit?.nearest_rrts_station?.name ?? '—'}</b>{' '}
            {transit?.nearest_rrts_station ? `(${transit.nearest_rrts_station.distance_km} km)` : ''}
          </p>
          <p className="text-[11px] text-slate-600">
            AQI Stn: <b>{aqi?.nearest_station?.location_name ?? '—'}</b>{' '}
            {aqi?.nearest_station ? `(${aqi.nearest_station.distance_km} km)` : ''}
          </p>
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-slate-100 grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
        <div className="flex items-center justify-between gap-2 p-3 rounded-lg bg-emerald-50/60 border border-emerald-200">
          <div>
            <p className="font-semibold text-emerald-950">Sentinel-2 NDVI vs. OSM Parks</p>
            <p className="text-[11px] text-emerald-900">
              {latestNdvi
                ? `Mean NDVI: ${latestNdvi.mean_ndvi ?? '—'} (${latestNdvi.veg_pct_gt_0_20 ?? '—'}% > 0.20, ${latestNdvi.acquisition_date}) • OSM spaces (1.5 km): ${greenCover?.osm_pagination.total ?? 0}`
                : 'No NDVI summary loaded'}
            </p>
          </div>
          <Badge tone="high">10m Sentinel-2</Badge>
        </div>

        <div className="flex items-center justify-between gap-2 p-3 rounded-lg bg-slate-100 border border-slate-300 border-dashed">
          <div>
            <p className="font-semibold text-slate-900">
              Proposed Future Infrastructure ({futureInfra?.projects.length ?? 0})
            </p>
            <p className="text-[11px] text-slate-600">
              {futureInfra?.projects.map((p) => `${p.project_code} (${p.status})`).join(' • ') || 'None'}
            </p>
          </div>
          <Badge tone="unavailable">Excluded from Current</Badge>
        </div>
      </div>
    </Card>
  );
};
