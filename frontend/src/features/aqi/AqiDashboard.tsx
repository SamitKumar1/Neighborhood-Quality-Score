import React, { useMemo, useState } from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { FilterBar } from '../../components/common/FilterBar';
import { DataTable } from '../../components/tables/DataTable';
import { TimeSeriesChart, type TimeSeriesTrace } from '../../components/charts/TimeSeriesChart';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { IndicatorHeader } from '../../components/indicators/IndicatorHeader';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import type { AqiObservationOut, AqiStationAssociationOut } from '../../types/api';

const APPROVED_V1_POLLUTANTS = ['PM2.5', 'PM10', 'NO2', 'SO2', 'NH3'] as const;

const POLLUTANT_COLORS: Record<string, string> = {
  'PM2.5': '#b91c1c',
  PM10: '#d97706',
  NO2: '#1d4ed8',
  SO2: '#0f766e',
  NH3: '#7c3aed',
};

interface AqiDashboardProps {
  localityCode: string;
}

export const AqiDashboard: React.FC<AqiDashboardProps> = ({ localityCode }) => {
  const [selectedPollutant, setSelectedPollutant] = useState<string>('PM2.5');
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');
  const invalidDateRange = Boolean(startDate && endDate && startDate > endDate);

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      invalidDateRange
        ? Promise.resolve(null)
        : apiClient.getLocalityAqi(
            localityCode,
            {
              pollutant: selectedPollutant === 'ALL' ? undefined : selectedPollutant,
              start_date: startDate || undefined,
              end_date: endDate || undefined,
              limit: 200,
            },
            signal,
          ),
    [localityCode, selectedPollutant, startDate, endDate, invalidDateRange],
  );

  const chartTraces = useMemo<TimeSeriesTrace[]>(() => {
    if (!data?.observations.length) return [];
    const byPollutant = new Map<string, AqiObservationOut[]>();
    for (const obs of data.observations) {
      if (!APPROVED_V1_POLLUTANTS.includes(obs.pollutant_code as (typeof APPROVED_V1_POLLUTANTS)[number])) {
        continue;
      }
      const list = byPollutant.get(obs.pollutant_code) ?? [];
      list.push(obs);
      byPollutant.set(obs.pollutant_code, list);
    }

    return Array.from(byPollutant.entries()).map(([code, list]) => {
      const sorted = [...list].sort((a, b) => a.observed_date.localeCompare(b.observed_date));
      return {
        name: `${code} (${sorted[0]?.averaging_period || '24H'})`,
        color: POLLUTANT_COLORS[code] || '#1e3a5f',
        points: sorted.map((obs) => ({
          x: obs.observed_date,
          y: obs.value,
          note:
            obs.value === null
              ? `${obs.missingness_status} (missing, not zero-imputed)`
              : `Dataset: ${obs.source_dataset_code}`,
        })),
      };
    });
  }, [data]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    const codes = new Set<string>();
    data.station_associations.forEach((s) => codes.add(s.dataset_code));
    data.observations.forEach((o) => codes.add(o.source_dataset_code));
    return Array.from(codes);
  }, [data]);

  const observationPeriodText = useMemo(() => {
    if (!data?.observations.length) return 'No observations in selected range';
    const dates = data.observations.map((o) => o.observed_date).sort();
    return `${dates[0]} to ${dates[dates.length - 1]} (${data.observations.length} loaded of ${data.pagination.total})`;
  }, [data]);

  if (invalidDateRange) {
    return (
      <div className="space-y-4">
        <ErrorState
          title="Invalid Date Range"
          message={`Start date (${startDate}) cannot be after end date (${endDate}). Reset dates to view station observations.`}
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
  if (loading) return <LoadingState message="Loading station AQI observations…" />;
  if (error || !data) {
    return <ErrorState message={error || 'Unable to load AQI observations.'} onRetry={refetch} />;
  }

  const nearest = data.nearest_station;
  const primaryUnit = data.observations[0]?.unit || 'ug/m3';
  const nonNullCount = data.observations.filter((o) => o.value !== null).length;

  return (
    <div className="space-y-6">
      <IndicatorHeader
        title={`Air Quality (Station Context) — ${data.locality_name}`}
        confidence={data.coordinate_confidence}
        metadata={data.metadata}
      />

      <DisclosureBanner
        title="Monitoring-Station Proxy & V1 Pollutant Scope"
        tone={nearest && nearest.distance_km > 5 ? 'warning' : 'info'}
        items={[
          nearest
            ? `Readings originate from CPCB monitoring station "${nearest.official_name}" (${nearest.distance_km} km away via ${nearest.distance_method}) — not from an in-locality sensor inside ${data.locality_name}.`
            : 'No monitoring station association available.',
          'V1 includes strictly 5 verified 24H pollutants: PM2.5, PM10, NO2, SO2, and NH3. Daily CO/O3 means (not CPCB 8H maxima) and unavailable Pb are excluded.',
          'Missing pollutant observations remain NULL and are shown as gaps in Plotly series (never imputed as zero).',
        ]}
      />

      {nearest && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card title="Nearest Station">
            <p className="text-sm font-semibold text-slate-900">{nearest.official_name}</p>
            <p className="text-xs text-slate-500 mt-1">
              {nearest.location_name || nearest.station_code}
            </p>
          </Card>
          <Card title="Station-to-Locality Distance">
            <p className="text-xl font-bold text-slate-900 tabular-nums">
              {nearest.distance_km} km
            </p>
            <p className="text-xs text-slate-500 mt-1">{nearest.distance_method}</p>
          </Card>
          <Card title="Station Coverage">
            <Badge tone={nearest.distance_km <= 2 ? 'high' : nearest.distance_km <= 3 ? 'medium' : 'low'}>
              {nearest.coverage_status}
            </Badge>
            <p className="text-xs text-slate-500 mt-2">
              {data.station_associations.length} regional station association(s)
            </p>
          </Card>
          <Card title="Loaded Observations">
            <p className="text-xl font-bold text-slate-900 tabular-nums">
              {nonNullCount} / {data.observations.length}
            </p>
            <p className="text-xs text-slate-500 mt-1">
              Observed values ({data.pagination.total} total matching rows)
            </p>
          </Card>
        </div>
      )}

      <FilterBar>
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-semibold text-slate-600 mr-1">Pollutant (V1):</span>
          <Button
            size="sm"
            variant={selectedPollutant === 'ALL' ? 'primary' : 'secondary'}
            onClick={() => setSelectedPollutant('ALL')}
          >
            All 5 Approved
          </Button>
          {APPROVED_V1_POLLUTANTS.map((p) => (
            <Button
              key={p}
              size="sm"
              variant={selectedPollutant === p ? 'primary' : 'secondary'}
              onClick={() => setSelectedPollutant(p)}
            >
              {p}
            </Button>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-2 ml-auto text-xs">
          <label className="flex items-center gap-1 text-slate-600">
            From:
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="rounded border border-slate-300 bg-white px-2 py-1 text-xs"
            />
          </label>
          <label className="flex items-center gap-1 text-slate-600">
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
              Clear Dates
            </Button>
          )}
        </div>
      </FilterBar>

      <Card
        title="Historical Pollutant Time Series"
        subtitle={
          nearest
            ? `Station ${nearest.official_name} (${nearest.distance_km} km from ${data.locality_name}) • Unit: ${primaryUnit}`
            : `Unit: ${primaryUnit}`
        }
      >
        {chartTraces.length > 0 ? (
          <TimeSeriesChart
            unit={primaryUnit}
            series={chartTraces}
            showRangeSelector
            height={360}
          />
        ) : (
          <EmptyState
            title="No AQI observations for current filter"
            description="Adjust pollutant selection or date bounds to inspect available station observations."
          />
        )}
      </Card>

      <Card
        title="Associated CPCB Monitoring Stations"
        subtitle="Distances are WGS84 geodesic from the canonical locality reference point."
      >
        <DataTable<AqiStationAssociationOut>
          rowKey={(s) => s.station_code}
          rows={data.station_associations}
          columns={[
            { key: 'code', header: 'Station Code', render: (s) => <span className="font-mono">{s.station_code}</span> },
            { key: 'name', header: 'Official Name', render: (s) => s.official_name },
            { key: 'loc', header: 'Location', render: (s) => s.location_name || '—' },
            { key: 'coords', header: 'Coordinates', render: (s) => `${s.latitude.toFixed(4)}, ${s.longitude.toFixed(4)}` },
            { key: 'dist', header: 'Distance (km)', align: 'right', render: (s) => s.distance_km.toFixed(3) },
            { key: 'cov', header: 'Coverage Status', render: (s) => s.coverage_status },
          ]}
        />
      </Card>

      <Card
        title={`Station Observation Records (Showing ${data.observations.length} of ${data.pagination.total})`}
        subtitle="Null values represent missing source records and are never replaced with zero."
      >
        {data.observations.length > 0 ? (
          <DataTable<AqiObservationOut>
            rowKey={(o, idx) => `${o.observed_date}-${o.pollutant_code}-${idx}`}
            rows={data.observations.slice(0, 50)}
            columns={[
              { key: 'date', header: 'Date', render: (o) => <span className="font-mono">{o.observed_date}</span> },
              { key: 'pol', header: 'Pollutant', render: (o) => <span className="font-semibold">{o.pollutant_code}</span> },
              {
                key: 'val',
                header: 'Concentration',
                align: 'right',
                render: (o) => (o.value !== null ? `${o.value} ${o.unit}` : <span className="text-slate-400">NULL</span>),
              },
              { key: 'avg', header: 'Period', render: (o) => o.averaging_period },
              { key: 'miss', header: 'Missingness', render: (o) => o.missingness_status },
              { key: 'src', header: 'Dataset', render: (o) => <span className="font-mono">{o.source_dataset_code}</span> },
            ]}
          />
        ) : (
          <EmptyState
            title="No matching AQI rows"
            description="No historical pollutant rows matched the selected filters."
          />
        )}
      </Card>

      <EvidencePanel
        title="AQI Evidence & Methodology Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        observationPeriod={observationPeriodText}
        measurementMethodology="CPCB 24-hour station pollutant records matched to locality via nearest WGS84 geodesic monitoring station; excludes 24H CO/O3 means and Pb."
        confidence={data.coordinate_confidence}
        coverage={nearest ? `${nearest.coverage_status} (${nearest.distance_km} km station distance); ${nonNullCount}/${data.observations.length} observed in slice` : 'No station'}
      />
    </div>
  );
};
