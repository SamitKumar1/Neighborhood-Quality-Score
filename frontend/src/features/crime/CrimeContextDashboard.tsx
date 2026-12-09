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
import type { CrimeObservationOut } from '../../types/api';

interface CrimeContextDashboardProps {
  localityCode: string;
}

export const CrimeContextDashboard: React.FC<CrimeContextDashboardProps> = ({
  localityCode,
}) => {
  const [selectedYear, setSelectedYear] = useState<string>('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');

  const { data: allData } = useApiQuery(
    (signal) => apiClient.getLocalityCrime(localityCode, { limit: 200 }, signal),
    [localityCode],
  );

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      apiClient.getLocalityCrime(
        localityCode,
        {
          year: selectedYear ? Number(selectedYear) : undefined,
          crime_category: selectedCategory || undefined,
          limit: 200,
        },
        signal,
      ),
    [localityCode, selectedYear, selectedCategory],
  );

  const availableYears = useMemo(() => {
    const sourceRows = allData?.observations ?? data?.observations ?? [];
    return Array.from(new Set(sourceRows.map((o) => o.reporting_year))).sort((a, b) => b - a);
  }, [allData, data]);

  const availableCategories = useMemo(() => {
    const sourceRows = allData?.observations ?? data?.observations ?? [];
    return Array.from(new Set(sourceRows.map((o) => o.crime_category))).sort();
  }, [allData, data]);

  const trendTraces = useMemo<TimeSeriesTrace[]>(() => {
    if (!data?.observations.length) return [];
    const grouped = new Map<string, CrimeObservationOut[]>();
    for (const obs of data.observations) {
      const key = `${obs.administrative_unit} — ${obs.crime_category}`;
      const list = grouped.get(key) ?? [];
      list.push(obs);
      grouped.set(key, list);
    }

    const palette = ['#1e3a5f', '#b91c1c', '#0f766e', '#d97706', '#7c3aed', '#0369a1'];
    return Array.from(grouped.entries())
      .slice(0, 6)
      .map(([seriesName, rows], idx) => {
        const sorted = [...rows].sort((a, b) => a.reporting_year - b.reporting_year);
        return {
          name: seriesName,
          color: palette[idx % palette.length],
          points: sorted.map((r) => ({
            x: String(r.reporting_year),
            y: r.cases_count ?? null,
            note: `Scope: ${r.geographic_resolution} • Authority: ${r.reporting_authority}`,
          })),
        };
      });
  }, [data]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.observations.map((o) => o.source_dataset_code)));
  }, [data]);

  if (loading) return <LoadingState message="Loading macro district/city crime context…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load crime context data.'}
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-6">
      <IndicatorHeader
        title={`Crime Context (Macro Only) — Viewing alongside ${data.locality_name}`}
        metadata={data.metadata}
      />

      <DisclosureBanner
        title={`Strict Macro Geographic Scope: ${data.context_scope}`}
        tone="warning"
        items={[
          `These records reflect ${data.context_scope} and NOT locality-level crime statistics for ${data.locality_name}.`,
          'District/metro-city crime statistics are never converted into locality-level counts, pins, or safety scores.',
          '2023–2024 NCRB district reports and 2017–2024 UP SCRB PDFs remain unavailable; IPC->BNS transition took effect July 2024.',
        ]}
      />

      <FilterBar>
        <label className="flex items-center gap-1.5 text-xs text-slate-700">
          <span className="font-semibold">Reporting Year:</span>
          <select
            value={selectedYear}
            onChange={(e) => setSelectedYear(e.target.value)}
            className="rounded border border-slate-300 bg-white px-2.5 py-1 text-xs"
          >
            <option value="">All Available Years</option>
            {availableYears.map((yr) => (
              <option key={yr} value={String(yr)}>
                {yr}
              </option>
            ))}
          </select>
        </label>

        <label className="flex items-center gap-1.5 text-xs text-slate-700">
          <span className="font-semibold">Crime Category:</span>
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="rounded border border-slate-300 bg-white px-2.5 py-1 text-xs"
          >
            <option value="">All Categories</option>
            {availableCategories.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </label>

        {(selectedYear || selectedCategory) && (
          <Button
            size="sm"
            variant="ghost"
            onClick={() => {
              setSelectedYear('');
              setSelectedCategory('');
            }}
          >
            Clear Filters
          </Button>
        )}
      </FilterBar>

      <Card
        title="Annual Macro Crime Context Series"
        subtitle="Series are explicitly keyed by District / Metro City administrative unit (up to 6 visible series)."
      >
        {trendTraces.length > 0 ? (
          <TimeSeriesChart
            unit="cases"
            series={trendTraces}
            showRangeSelector={false}
            height={340}
          />
        ) : (
          <EmptyState
            title="No macro crime observations in filter"
            description="Reset year or category filters to view available NCRB/UP SCRB records."
          />
        )}
      </Card>

      <Card
        title={`Official Macro Crime Records (${data.observations.length} of ${data.pagination.total})`}
        subtitle="Geographic resolution is strictly district or metro_city."
      >
        {data.observations.length > 0 ? (
          <DataTable<CrimeObservationOut>
            rowKey={(c, idx) =>
              `${c.administrative_unit}-${c.reporting_year}-${c.crime_category}-${idx}`
            }
            rows={data.observations}
            columns={[
              { key: 'year', header: 'Year', render: (c) => <span className="font-mono">{c.reporting_year}</span> },
              { key: 'unit_admin', header: 'Administrative Unit', render: (c) => c.administrative_unit },
              { key: 'res', header: 'Scope', render: (c) => <Badge tone="info">{c.geographic_resolution}</Badge> },
              { key: 'cat', header: 'Category', render: (c) => c.crime_category },
              {
                key: 'cases',
                header: 'Reported Cases',
                align: 'right',
                render: (c) => (c.cases_count != null ? c.cases_count.toLocaleString() : 'NULL'),
              },
              {
                key: 'rate',
                header: 'Rate / 100k',
                align: 'right',
                render: (c) => (c.rate_per_100k != null ? c.rate_per_100k.toFixed(1) : '—'),
              },
              { key: 'auth', header: 'Authority', render: (c) => c.reporting_authority },
              { key: 'lim', header: 'Notes', render: (c) => c.limitations || 'Macro context only' },
            ]}
          />
        ) : (
          <EmptyState title="No crime rows matched filter" description="Select All Years or All Categories." />
        )}
      </Card>

      <EvidencePanel
        title="Crime Context Evidence & Provenance Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        sourceOrganization="NCRB (Ministry of Home Affairs) & UP Police SCRB"
        observationPeriod={
          availableYears.length > 0
            ? `${availableYears[availableYears.length - 1]}–${availableYears[0]} Annual`
            : 'Historical Annual'
        }
        measurementMethodology="Official district and metropolitan-city annual crime totals preserved strictly at macro administrative resolution; never downscaled to locality polygons or point buffers."
        confidence="Conditional (Macro Context Only)"
        coverage={`${data.pagination.total} district/metro-city records`}
      />
    </div>
  );
};
