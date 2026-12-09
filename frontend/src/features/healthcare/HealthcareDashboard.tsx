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
import type { FacilityItemOut, HealthcareCategorySummaryOut } from '../../types/api';

const HEALTHCARE_CATEGORIES = [
  { id: '', label: 'All Categories' },
  { id: 'hospital', label: 'Hospitals' },
  { id: 'clinic', label: 'Clinics' },
  { id: 'pharmacy', label: 'Pharmacies' },
  { id: 'doctors', label: 'Doctors' },
  { id: 'centre', label: 'Centres' },
  { id: 'dentist', label: 'Dentists' },
  { id: 'diagnostic_laboratory', label: 'Diagnostic Labs' },
];

interface HealthcareDashboardProps {
  localityCode: string;
}

export const HealthcareDashboard: React.FC<HealthcareDashboardProps> = ({
  localityCode,
}) => {
  const [radiusKm, setRadiusKm] = useState<number>(5);
  const [category, setCategory] = useState<string>('');

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      apiClient.getLocalityHealthcare(
        localityCode,
        {
          radius_km: radiusKm,
          category: category || undefined,
          limit: 200,
        },
        signal,
      ),
    [localityCode, radiusKm, category],
  );

  const summaryRows = useMemo(() => {
    if (!data) return [];
    return Object.entries(data.category_summary).map(([cat, stats]) => ({
      category: cat,
      ...stats,
    }));
  }, [data]);

  const chartSeries = useMemo(() => {
    if (!summaryRows.length) return [];
    const cats = summaryRows.map((r) => r.category);
    return [
      {
        name: 'Within 1 km',
        categories: cats,
        values: summaryRows.map((r) => r.within_1km),
        color: '#0f766e',
      },
      {
        name: 'Within 3 km',
        categories: cats,
        values: summaryRows.map((r) => r.within_3km),
        color: '#1d4ed8',
      },
      {
        name: 'Within 5 km',
        categories: cats,
        values: summaryRows.map((r) => r.within_5km),
        color: '#1e3a5f',
      },
    ];
  }, [summaryRows]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.facilities.map((f) => f.source.dataset_code)));
  }, [data]);

  if (loading) return <LoadingState message="Loading healthcare facility evidence…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load healthcare accessibility data.'}
        onRetry={refetch}
      />
    );
  }

  const hosp = data.category_summary.hospital;
  const clinic = data.category_summary.clinic;

  return (
    <div className="space-y-6">
      <IndicatorHeader
        title={`Healthcare Accessibility — ${data.locality_name}`}
        confidence={data.coordinate_confidence}
        metadata={data.metadata}
      />

      <DisclosureBanner
        title="Strict Healthcare Category Separation"
        tone="info"
        items={[
          'Hospitals, clinics, pharmacies, doctors, centres, dentists, and diagnostic laboratories are tracked and counted separately — never merged into a single misleading total.',
          'OSM healthcare tags do not reliably encode bed counts, emergency care capability, or specialty accreditation.',
        ]}
      />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card title="Hospitals (Separate)" subtitle="Primary acute care category">
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {hosp?.within_5km ?? 0} <span className="text-xs font-normal text-slate-500">within 5 km</span>
          </p>
          <p className="text-xs text-slate-600 mt-2">
            1 km: <strong>{hosp?.within_1km ?? 0}</strong> • 3 km: <strong>{hosp?.within_3km ?? 0}</strong>
          </p>
          <p className="text-xs text-slate-500 mt-1 truncate" title={hosp?.nearest_name || undefined}>
            Nearest: {hosp?.nearest_km != null ? `${hosp.nearest_name} (${hosp.nearest_km} km)` : 'None within radius'}
          </p>
        </Card>

        <Card title="Clinics (Separate)" subtitle="Outpatient clinic category">
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {clinic?.within_5km ?? 0} <span className="text-xs font-normal text-slate-500">within 5 km</span>
          </p>
          <p className="text-xs text-slate-600 mt-2">
            1 km: <strong>{clinic?.within_1km ?? 0}</strong> • 3 km: <strong>{clinic?.within_3km ?? 0}</strong>
          </p>
          <p className="text-xs text-slate-500 mt-1 truncate" title={clinic?.nearest_name || undefined}>
            Nearest: {clinic?.nearest_km != null ? `${clinic.nearest_name} (${clinic.nearest_km} km)` : 'None within radius'}
          </p>
        </Card>

        <Card title="Other Healthcare Categories" subtitle="Pharmacies, doctors, labs & centres">
          <div className="space-y-1 text-xs text-slate-700">
            {summaryRows
              .filter((r) => r.category !== 'hospital' && r.category !== 'clinic')
              .map((r) => (
                <div key={r.category} className="flex justify-between">
                  <span className="capitalize">{r.category.replace('_', ' ')}</span>
                  <span className="font-mono font-semibold">{r.within_5km} (&lt;= 5 km)</span>
                </div>
              ))}
          </div>
        </Card>
      </div>

      <FilterBar>
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-semibold text-slate-600 mr-1">Radius:</span>
          {[1, 3, 5].map((r) => (
            <Button
              key={r}
              size="sm"
              variant={radiusKm === r ? 'primary' : 'secondary'}
              onClick={() => setRadiusKm(r)}
            >
              {r} km
            </Button>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-1.5 ml-auto">
          <span className="text-xs font-semibold text-slate-600 mr-1">Category:</span>
          {HEALTHCARE_CATEGORIES.map((cat) => (
            <Button
              key={cat.id || 'all'}
              size="sm"
              variant={category === cat.id ? 'primary' : 'secondary'}
              onClick={() => setCategory(cat.id)}
            >
              {cat.label}
            </Button>
          ))}
        </div>
      </FilterBar>

      <Card
        title={`Healthcare Category Counts Across 1 km / 3 km / 5 km (Query Radius: ${data.radius_km} km)`}
        subtitle="Each category stays independent in the breakdown."
      >
        {chartSeries.length > 0 ? (
          <ComparisonBarChart unit="facilities" series={chartSeries} height={300} />
        ) : (
          <EmptyState
            title="No healthcare summary data"
            description="No facilities mapped within the selected radius."
          />
        )}
      </Card>

      <Card title="Distance Summary by Healthcare Category">
        <DataTable<HealthcareCategorySummaryOut & { category: string }>
          rowKey={(r) => r.category}
          rows={summaryRows}
          columns={[
            { key: 'cat', header: 'Category', render: (r) => <Badge tone="neutral">{r.category}</Badge> },
            { key: 'd1', header: '<= 1 km', align: 'right', render: (r) => r.within_1km },
            { key: 'd3', header: '<= 3 km', align: 'right', render: (r) => r.within_3km },
            { key: 'd5', header: '<= 5 km', align: 'right', render: (r) => r.within_5km },
            {
              key: 'near',
              header: 'Nearest Facility',
              render: (r) =>
                r.nearest_km != null ? `${r.nearest_name || 'Unnamed'} (${r.nearest_km} km)` : '—',
            },
          ]}
        />
      </Card>

      <Card
        title={`Individual Healthcare Facilities (${data.facilities.length} of ${data.pagination.total} within ${data.radius_km} km)`}
      >
        {data.facilities.length > 0 ? (
          <DataTable<FacilityItemOut>
            rowKey={(f) => f.facility_code}
            rows={data.facilities}
            columns={[
              {
                key: 'name',
                header: 'Facility Name',
                render: (f) => f.name || <span className="text-slate-400 italic">Unnamed ({f.facility_code})</span>,
              },
              {
                key: 'cat',
                header: 'Category',
                render: (f) => (
                  <Badge tone={f.category === 'hospital' ? 'high' : f.category === 'clinic' ? 'info' : 'neutral'}>
                    {f.category}
                  </Badge>
                ),
              },
              {
                key: 'dist',
                header: 'Distance (km)',
                align: 'right',
                render: (f) => f.distance_km.toFixed(3),
              },
              {
                key: 'src',
                header: 'Source / OSM ID',
                render: (f) => (
                  <span className="font-mono text-[11px]">
                    {f.source.name} ({f.original_record_id})
                  </span>
                ),
              },
              { key: 'val', header: 'Validation', render: (f) => f.validation_status },
            ]}
          />
        ) : (
          <EmptyState
            title="No healthcare facilities match this filter"
            description="Select All Categories or increase the search radius."
          />
        )}
      </Card>

      <EvidencePanel
        title="Healthcare Evidence & Provenance Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        sourceOrganization="OpenStreetMap Contributors"
        measurementMethodology="PostGIS WGS84 geodesic buffers at 1 km, 3 km, and 5 km from canonical locality reference points with strict category segregation."
        confidence={data.coordinate_confidence}
        coverage={`${data.pagination.total} facilities matching current filter within ${data.radius_km} km`}
      />
    </div>
  );
};
