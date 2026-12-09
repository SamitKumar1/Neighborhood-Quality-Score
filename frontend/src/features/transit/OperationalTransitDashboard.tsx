import React, { useMemo, useState } from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { FilterBar } from '../../components/common/FilterBar';
import { DataTable } from '../../components/tables/DataTable';
import { ComparisonBarChart } from '../../components/charts/ComparisonBarChart';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { IndicatorHeader } from '../../components/indicators/IndicatorHeader';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import type { TransitItemOut } from '../../types/api';

const TRANSIT_TYPES = [
  { id: '', label: 'All Operational Types' },
  { id: 'metro_station', label: 'Metro Stations' },
  { id: 'rrts_station', label: 'RRTS Stations' },
  { id: 'expressway', label: 'Expressways' },
  { id: 'elevated_road', label: 'Elevated Roads' },
  { id: 'arterial_road', label: 'Arterial Roads' },
];

interface OperationalTransitDashboardProps {
  localityCode: string;
}

export const OperationalTransitDashboard: React.FC<OperationalTransitDashboardProps> = ({
  localityCode,
}) => {
  const [infraType, setInfraType] = useState<string>('');

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      apiClient.getLocalityTransit(
        localityCode,
        { infrastructure_type: infraType || undefined },
        signal,
      ),
    [localityCode, infraType],
  );

  const chartSeries = useMemo(() => {
    if (!data?.operational_assets.length) return [];
    const topAssets = data.operational_assets.slice(0, 12);
    return [
      {
        name: 'Geodesic Distance (km)',
        categories: topAssets.map((a) => `${a.name} (${a.infra_type})`),
        values: topAssets.map((a) => a.distance_km),
        color: '#0f766e',
      },
    ];
  }, [data]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.operational_assets.map((a) => a.source_dataset_code)));
  }, [data]);

  if (loading) return <LoadingState message="Loading operational transit proximity…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load operational transit data.'}
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-6">
      <IndicatorHeader
        title={`Operational Transit & Corridors — ${data.locality_name}`}
        confidence={data.coordinate_confidence}
        metadata={data.metadata}
      />

      <DisclosureBanner
        title="Operational Scope & Geodesic Proximity Disclosure"
        tone="info"
        items={[
          `Includes operational assets only (INFRA-01 through INFRA-07). Proposed future projects (${data.proposed_infrastructure_excluded.join(', ')}) are strictly excluded from operational transit outputs.`,
          'Straight-line WGS84 geodesic distance to a metro/RRTS station or highway corridor does not represent direct feeder connectivity, walking access, or road travel time.',
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card title="Nearest Operational Metro">
          <p className="text-xl font-bold text-slate-900 tabular-nums">
            {data.nearest_metro_station ? `${data.nearest_metro_station.distance_km} km` : '—'}
          </p>
          <p className="text-xs text-slate-600 mt-1 truncate">
            {data.nearest_metro_station
              ? `${data.nearest_metro_station.name}${data.nearest_metro_station.line_name ? ` (${data.nearest_metro_station.line_name})` : ''}`
              : 'No metro station in current filter'}
          </p>
        </Card>

        <Card title="Nearest Operational RRTS">
          <p className="text-xl font-bold text-slate-900 tabular-nums">
            {data.nearest_rrts_station ? `${data.nearest_rrts_station.distance_km} km` : '—'}
          </p>
          <p className="text-xs text-slate-600 mt-1 truncate">
            {data.nearest_rrts_station ? data.nearest_rrts_station.name : 'No RRTS station in current filter'}
          </p>
        </Card>

        <Card title="Nearest Expressway">
          <p className="text-xl font-bold text-slate-900 tabular-nums">
            {data.nearest_expressway_km != null ? `${data.nearest_expressway_km} km` : '—'}
          </p>
          <p className="text-xs text-slate-500 mt-1">Operational corridor proximity</p>
        </Card>

        <Card title="Nearest Elevated Road">
          <p className="text-xl font-bold text-slate-900 tabular-nums">
            {data.nearest_elevated_road_km != null ? `${data.nearest_elevated_road_km} km` : '—'}
          </p>
          <p className="text-xs text-slate-500 mt-1">Operational corridor proximity</p>
        </Card>
      </div>

      <FilterBar>
        <span className="text-xs font-semibold text-slate-600 mr-1">Operational Type:</span>
        <div className="flex flex-wrap gap-1.5">
          {TRANSIT_TYPES.map((t) => (
            <Button
              key={t.id || 'all'}
              size="sm"
              variant={infraType === t.id ? 'primary' : 'secondary'}
              onClick={() => setInfraType(t.id)}
            >
              {t.label}
            </Button>
          ))}
        </div>
      </FilterBar>

      <Card
        title="Closest Operational Transit & Road Features (Geodesic km)"
        subtitle="Lower bars indicate closer straight-line proximity; does not confirm direct entry/exit ramps or interchange timing."
      >
        {chartSeries.length > 0 ? (
          <ComparisonBarChart unit="km" series={chartSeries} height={310} />
        ) : (
          <EmptyState
            title="No operational features match filter"
            description="Select All Operational Types to inspect all stations and corridors."
          />
        )}
      </Card>

      <Card
        title={`Operational Infrastructure Inventory (${data.operational_assets.length})`}
        subtitle={`Excludes proposed projects: ${data.proposed_infrastructure_excluded.join(', ')}`}
      >
        {data.operational_assets.length > 0 ? (
          <DataTable<TransitItemOut>
            rowKey={(item) => item.infra_code}
            rows={data.operational_assets}
            columns={[
              { key: 'name', header: 'Asset Name', render: (i) => i.name },
              { key: 'type', header: 'Type', render: (i) => <Badge tone="info">{i.infra_type}</Badge> },
              { key: 'status', header: 'Status', render: (i) => <Badge tone="high">{i.operational_status}</Badge> },
              { key: 'line', header: 'Line / Network', render: (i) => i.line_name || i.network || '—' },
              { key: 'dist', header: 'Distance (km)', align: 'right', render: (i) => i.distance_km.toFixed(3) },
              { key: 'oid', header: 'Source ID', render: (i) => <span className="font-mono text-[11px]">{i.original_record_id}</span> },
            ]}
          />
        ) : (
          <EmptyState
            title="No operational assets found"
            description="Clear the operational type filter to inspect all operational stations and corridors."
          />
        )}
      </Card>

      <EvidencePanel
        title="Operational Transit Evidence & Provenance Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        measurementMethodology="PostGIS WGS84 geodesic distances from canonical locality reference point to operational Metro/RRTS stations and expressway/elevated/arterial road geometries."
        confidence={data.coordinate_confidence}
        coverage={`${data.operational_assets.length} operational assets matched (proposed INFRA-08/09 separated)`}
      />
    </div>
  );
};
