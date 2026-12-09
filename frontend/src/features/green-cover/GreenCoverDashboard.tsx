import React, { useMemo, useState } from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { FilterBar } from '../../components/common/FilterBar';
import { DataTable } from '../../components/tables/DataTable';
import { TimeSeriesChart } from '../../components/charts/TimeSeriesChart';
import { DistributionChart } from '../../components/charts/DistributionChart';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { IndicatorHeader } from '../../components/indicators/IndicatorHeader';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import type { GreenSpaceOut, SatelliteNdviOut } from '../../types/api';

interface GreenCoverDashboardProps {
  localityCode: string;
}

export const GreenCoverDashboard: React.FC<GreenCoverDashboardProps> = ({
  localityCode,
}) => {
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');
  const invalidDateRange = Boolean(startDate && endDate && startDate > endDate);

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      invalidDateRange
        ? Promise.resolve(null)
        : apiClient.getLocalityGreenCover(
            localityCode,
            {
              start_date: startDate || undefined,
              end_date: endDate || undefined,
              limit: 200,
            },
            signal,
          ),
    [localityCode, startDate, endDate, invalidDateRange],
  );

  const ndviSorted = useMemo(() => {
    if (!data) return [];
    return [...data.satellite_vegetation].sort((a, b) =>
      a.acquisition_date.localeCompare(b.acquisition_date),
    );
  }, [data]);

  const ndviSeries = useMemo(
    () => [
      {
        name: 'Vegetated Area % (NDVI > 0.20)',
        color: '#15803d',
        points: ndviSorted.map((n) => ({
          x: n.acquisition_date,
          y: n.veg_pct_gt_0_20 ?? null,
          note: `${n.season_tag} • Mean NDVI: ${n.mean_ndvi?.toFixed(3) ?? 'NULL'} • Cloud: ${n.cloud_pct ?? 'N/A'}%`,
        })),
      },
      {
        name: 'Dense Vegetation % (NDVI > 0.30)',
        color: '#065f46',
        points: ndviSorted.map((n) => ({
          x: n.acquisition_date,
          y: n.dense_veg_pct_gt_0_30 ?? null,
          note: `${n.season_tag} • Scene: ${n.scene_id}`,
        })),
      },
    ],
    [ndviSorted],
  );

  const osmCategories = useMemo(() => {
    if (!data) return [];
    const counts = new Map<string, number>();
    for (const gs of data.osm_green_spaces) {
      counts.set(gs.category, (counts.get(gs.category) ?? 0) + 1);
    }
    return Array.from(counts.entries()).sort((a, b) => b[1] - a[1]);
  }, [data]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    const codes = new Set<string>();
    data.satellite_vegetation.forEach((n) => codes.add(n.source_dataset_code));
    data.osm_green_spaces.forEach((g) => codes.add(g.source_dataset_code));
    return Array.from(codes);
  }, [data]);

  if (invalidDateRange) {
    return (
      <div className="space-y-4">
        <ErrorState
          title="Invalid Date Range"
          message={`Start date (${startDate}) cannot be after end date (${endDate}). Reset dates to view Sentinel-2 NDVI scenes.`}
        />
        <Button
          size="sm"
          variant="primary"
          onClick={() => {
            setStartDate('');
            setEndDate('');
          }}
        >
          Reset Date Filter
        </Button>
      </div>
    );
  }
  if (loading) return <LoadingState message="Loading Sentinel-2 NDVI and OSM green spaces…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load green cover and green spaces data.'}
        onRetry={refetch}
      />
    );
  }

  const latestNdvi = data.satellite_vegetation[0];

  return (
    <div className="space-y-6">
      <IndicatorHeader
        title={`Green Cover & Green Spaces — ${data.locality_name}`}
        confidence={data.coordinate_confidence}
        metadata={data.metadata}
      />

      <DisclosureBanner
        title="Independent Environmental vs. Parkland Layers"
        tone="info"
        items={[
          'Sentinel-2 NDVI captures total spectral vegetation (trees, lawns, agriculture, vacant green lots) in a 1.5 km buffer — it must NOT be presented as accessible public parkland.',
          'OSM Green Spaces reflects crowd-mapped parks, gardens, and recreational spaces — it is NOT a complete census of all urban vegetation or private green cover.',
        ]}
      />

      {/* Section 1: Sentinel-2 NDVI */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              1. Sentinel-2 Satellite NDVI (10 m Resolution)
            </h3>
            <p className="text-xs text-slate-500">
              Seasonal spectral vegetation index within {latestNdvi?.buffer_km ?? 1.5} km circular buffer.
            </p>
          </div>
          <Badge tone="high">Satellite Layer (Separate)</Badge>
        </div>

        <FilterBar>
          <span className="text-xs font-semibold text-slate-600">Acquisition Date Filter:</span>
          <label className="flex items-center gap-1 text-xs text-slate-600">
            From:
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="rounded border border-slate-300 bg-white px-2 py-1 text-xs"
            />
          </label>
          <label className="flex items-center gap-1 text-xs text-slate-600">
            To:
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="rounded border border-slate-300 bg-white px-2 py-1 text-xs"
            />
          </label>
          {(startDate || endDate) && (
            <Button
              size="sm"
              variant="ghost"
              onClick={() => {
                setStartDate('');
                setEndDate('');
              }}
            >
              Reset
            </Button>
          )}
        </FilterBar>

        {latestNdvi && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card title="Latest Vegetated Area">
              <p className="text-xl font-bold text-slate-900 tabular-nums">
                {latestNdvi.veg_pct_gt_0_20 != null ? `${latestNdvi.veg_pct_gt_0_20.toFixed(1)}%` : 'NULL'}
              </p>
              <p className="text-xs text-slate-500 mt-1">
                NDVI &gt; 0.20 ({latestNdvi.season_tag})
              </p>
            </Card>
            <Card title="Latest Mean / Median NDVI">
              <p className="text-xl font-bold text-slate-900 tabular-nums">
                {latestNdvi.mean_ndvi != null ? latestNdvi.mean_ndvi.toFixed(4) : 'NULL'}
              </p>
              <p className="text-xs text-slate-500 mt-1">
                Median: {latestNdvi.median_ndvi != null ? latestNdvi.median_ndvi.toFixed(4) : 'NULL'}
              </p>
            </Card>
            <Card title="Spatial Resolution & Product">
              <p className="text-sm font-semibold text-slate-900">
                {latestNdvi.resolution_m} m — {latestNdvi.satellite_product}
              </p>
              <p className="text-xs text-slate-500 mt-1">
                Baseline: {latestNdvi.processing_baseline || 'Not specified'}
              </p>
            </Card>
            <Card title="Cloud & Coverage">
              <p className="text-xl font-bold text-slate-900 tabular-nums">
                {latestNdvi.cloud_pct != null ? `${latestNdvi.cloud_pct.toFixed(1)}%` : 'N/A'}
              </p>
              <p className="text-xs text-slate-500 mt-1">
                Scene cloud cover ({latestNdvi.acquisition_date})
              </p>
            </Card>
          </div>
        )}

        <Card
          title="Sentinel-2 NDVI Seasonal Trend"
          subtitle="Tracks vegetation share across acquisition dates without interpolating missing cloud-free scenes."
        >
          {ndviSorted.length > 0 ? (
            <TimeSeriesChart unit="%" series={ndviSeries} showRangeSelector={false} height={300} />
          ) : (
            <EmptyState
              title="No Sentinel-2 NDVI scenes found"
              description="No satellite vegetation observations match the selected date range."
            />
          )}
        </Card>

        <Card title={`Sentinel-2 Observation Scenes (${data.satellite_vegetation.length})`}>
          {data.satellite_vegetation.length > 0 ? (
            <DataTable<SatelliteNdviOut>
              rowKey={(n) => `${n.scene_id}-${n.acquisition_date}`}
              rows={data.satellite_vegetation}
              columns={[
                { key: 'date', header: 'Acquisition Date', render: (n) => <span className="font-mono">{n.acquisition_date}</span> },
                { key: 'period', header: 'Observation Period', render: (n) => n.observation_period },
                { key: 'season', header: 'Season', render: (n) => n.season_tag },
                {
                  key: 'mean',
                  header: 'Mean NDVI',
                  align: 'right',
                  render: (n) => (n.mean_ndvi != null ? n.mean_ndvi.toFixed(4) : 'NULL'),
                },
                {
                  key: 'veg',
                  header: 'Veg > 0.20 (%)',
                  align: 'right',
                  render: (n) => (n.veg_pct_gt_0_20 != null ? `${n.veg_pct_gt_0_20.toFixed(1)}%` : 'NULL'),
                },
                {
                  key: 'dense',
                  header: 'Dense > 0.30 (%)',
                  align: 'right',
                  render: (n) => (n.dense_veg_pct_gt_0_30 != null ? `${n.dense_veg_pct_gt_0_30.toFixed(1)}%` : 'NULL'),
                },
                {
                  key: 'cloud',
                  header: 'Cloud (%)',
                  align: 'right',
                  render: (n) => (n.cloud_pct != null ? `${n.cloud_pct.toFixed(1)}%` : '—'),
                },
                { key: 'res', header: 'Resolution', align: 'right', render: (n) => `${n.resolution_m} m` },
                { key: 'scene', header: 'Scene ID', render: (n) => <span className="font-mono text-[11px]">{n.scene_id}</span> },
              ]}
            />
          ) : (
            <EmptyState title="No NDVI scenes" description="Clear date filters to inspect all scenes." />
          )}
        </Card>
      </section>

      {/* Section 2: OSM Green Spaces */}
      <section className="space-y-4 pt-2 border-t border-slate-200">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              2. OSM Mapped Parks, Gardens & Green Spaces (Within 1.5 km)
            </h3>
            <p className="text-xs text-slate-500">
              Showing {data.osm_green_spaces.length} of {data.osm_pagination.total} mapped features • © OpenStreetMap contributors (ODbL).
            </p>
          </div>
          <Badge tone="info">OSM Parks Layer (Separate)</Badge>
        </div>

        <Card title="OSM Green-Space Category Breakdown">
          <DistributionChart
            unit="features"
            categories={osmCategories.map(([k]) => k)}
            counts={osmCategories.map(([, v]) => v)}
            height={240}
          />
        </Card>

        <Card
          title={`Mapped Green Spaces (${data.osm_green_spaces.length} of ${data.osm_pagination.total})`}
          subtitle="Distances are geodesic to feature point/polygon."
        >
          {data.osm_green_spaces.length > 0 ? (
            <DataTable<GreenSpaceOut>
              rowKey={(g) => g.space_code}
              rows={data.osm_green_spaces}
              columns={[
                {
                  key: 'name',
                  header: 'Name',
                  render: (g) => g.name || <span className="text-slate-400 italic">Unnamed ({g.space_code})</span>,
                },
                { key: 'cat', header: 'Category', render: (g) => <Badge tone="high">{g.category}</Badge> },
                { key: 'geom', header: 'Geometry', render: (g) => <span className="font-mono text-[11px]">{g.geometry_type}</span> },
                { key: 'dist', header: 'Distance (km)', align: 'right', render: (g) => g.distance_km.toFixed(3) },
                { key: 'oid', header: 'OSM ID', render: (g) => <span className="font-mono text-[11px]">{g.original_record_id}</span> },
                { key: 'attr', header: 'Attribution', render: (g) => g.attribution || '© OpenStreetMap contributors (ODbL)' },
              ]}
            />
          ) : (
            <EmptyState
              title="No OSM green spaces mapped within 1.5 km"
              description="OSM park mapping coverage may be incomplete for this reference buffer."
            />
          )}
        </Card>
      </section>

      <EvidencePanel
        title="Green Cover & Green-Space Evidence Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        sourceOrganization="Copernicus / ESA Sentinel-2 & OpenStreetMap Contributors"
        measurementMethodology="Two independent pipelines: (1) Sentinel-2 L2A 10 m NDVI computed over 1.5 km circular locality buffer; (2) OSM leisure/landuse green-space polygons and points within 1.5 km."
        confidence={data.coordinate_confidence}
        coverage={`${data.satellite_vegetation.length} satellite scenes; ${data.osm_pagination.total} OSM green spaces`}
      />
    </div>
  );
};
