import React, { useMemo, useState } from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { FilterBar } from '../../components/common/FilterBar';
import { DataTable } from '../../components/tables/DataTable';
import { DistributionChart } from '../../components/charts/DistributionChart';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { IndicatorHeader } from '../../components/indicators/IndicatorHeader';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import type { FacilityItemOut } from '../../types/api';

const EDUCATION_CATEGORIES = [
  { id: '', label: 'All Categories' },
  { id: 'school', label: 'Schools' },
  { id: 'college', label: 'Colleges' },
  { id: 'kindergarten', label: 'Kindergartens' },
  { id: 'university', label: 'Universities' },
];

interface EducationDashboardProps {
  localityCode: string;
}

export const EducationDashboard: React.FC<EducationDashboardProps> = ({
  localityCode,
}) => {
  const [radiusKm, setRadiusKm] = useState<number>(5);
  const [category, setCategory] = useState<string>('');

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      apiClient.getLocalitySchools(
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

  const distEntries = useMemo(() => {
    if (!data) return [];
    return Object.entries(data.category_distribution).sort((a, b) => b[1] - a[1]);
  }, [data]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.facilities.map((f) => f.source.dataset_code)));
  }, [data]);

  if (loading) return <LoadingState message="Loading education accessibility evidence…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load education accessibility data.'}
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-6">
      <IndicatorHeader
        title={`Education Accessibility — ${data.locality_name}`}
        confidence={data.coordinate_confidence}
        metadata={data.metadata}
      />

      <DisclosureBanner
        title="OSM Education Classification & Geodesic Limitations"
        tone="info"
        items={[
          'Counts for 1 km, 3 km, and 5 km reflect OSM features categorized specifically as "school". Colleges, kindergartens, and universities are reported separately.',
          'Not every OSM education feature represents an independently verified or government-accredited school; ownership is shown only where explicitly present in OSM tags.',
          'Distances are straight-line WGS84 geodesic from the canonical locality reference point — not road travel time.',
        ]}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card title="Schools <= 1 km">
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {data.school_within_1km}
          </p>
          <p className="text-xs text-slate-500 mt-1">Category: school only</p>
        </Card>
        <Card title="Schools <= 3 km">
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {data.school_within_3km}
          </p>
          <p className="text-xs text-slate-500 mt-1">Category: school only</p>
        </Card>
        <Card title="Schools <= 5 km">
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {data.school_within_5km}
          </p>
          <p className="text-xs text-slate-500 mt-1">Category: school only</p>
        </Card>
        <Card title="Nearest School">
          <p className="text-xl font-bold text-slate-900 tabular-nums">
            {data.nearest_school_km != null ? `${data.nearest_school_km} km` : 'Unavailable'}
          </p>
          <p className="text-xs text-slate-600 mt-1 truncate" title={data.nearest_school_name || undefined}>
            {data.nearest_school_name || 'No school mapped within 5 km'}
          </p>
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
          {EDUCATION_CATEGORIES.map((cat) => (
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
        title={`Education Category Distribution (Within ${data.radius_km} km)`}
        subtitle="Colleges, kindergartens, and universities remain distinguishable from schools."
      >
        <DistributionChart
          unit="facilities"
          categories={distEntries.map(([k]) => k)}
          counts={distEntries.map(([, v]) => v)}
          height={260}
        />
      </Card>

      <Card
        title={`Mapped Education Facilities (${data.facilities.length} of ${data.pagination.total} within ${data.radius_km} km)`}
        subtitle="Ownership and metadata are preserved verbatim from OpenStreetMap without fabrication."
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
                render: (f) => <Badge tone="info">{f.category}</Badge>,
              },
              {
                key: 'dist',
                header: 'Distance (km)',
                align: 'right',
                render: (f) => f.distance_km.toFixed(3),
              },
              {
                key: 'own',
                header: 'Ownership (if supported)',
                render: (f) => f.ownership || <span className="text-slate-400">Not reported</span>,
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
              {
                key: 'val',
                header: 'Validation',
                render: (f) => f.validation_status,
              },
            ]}
          />
        ) : (
          <EmptyState
            title="No facilities match this filter"
            description="Increase the search radius or choose another education category."
          />
        )}
      </Card>

      <EvidencePanel
        title="Education Evidence & Provenance Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        sourceOrganization="OpenStreetMap Contributors"
        measurementMethodology="PostGIS ST_DWithin / WGS84 geodesic proximity across 1 km, 3 km, and 5 km buffers from canonical locality reference point; facility categories preserved from OSM amenity tags."
        confidence={data.coordinate_confidence}
        coverage={`${data.pagination.total} facilities mapped within ${data.radius_km} km`}
      />
    </div>
  );
};
