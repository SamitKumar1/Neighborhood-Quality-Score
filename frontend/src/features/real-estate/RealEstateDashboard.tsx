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
import { UnavailableState } from '../../components/feedback/UnavailableState';
import type { MarketBenchmarkOut } from '../../types/api';
import { MarketTerminologyCard } from './MarketTerminologyCard';

type ProviderScope = 'ALL' | 'NHB' | 'RBI';

interface RealEstateDashboardProps {
  localityCode: string;
}

export const RealEstateDashboard: React.FC<RealEstateDashboardProps> = ({
  localityCode,
}) => {
  const [providerFilter, setProviderFilter] = useState<ProviderScope>('ALL');

  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getLocalityPropertyPrices(localityCode, signal),
    [localityCode],
  );

  const { nhbRows, rbiRows, nhbTraces, rbiTraces, latestNhbAssess, latestNhbMarket, latestRbi } =
    useMemo(() => {
      const benchmarks = data?.market_benchmarks ?? [];
      const nhb = benchmarks.filter((b) => b.provider === 'NHB');
      const rbi = benchmarks.filter((b) => b.provider === 'RBI');

      // Sort chronologically by YYYY-QN
      const sortAsc = (rows: MarketBenchmarkOut[]) =>
        [...rows].sort((a, b) => a.observation_quarter.localeCompare(b.observation_quarter));

      const nhbSorted = sortAsc(nhb);
      const rbiSorted = sortAsc(rbi);

      // Build unified quarter axis for NHB so missing trailing quarters in HPI@Market appear as explicit gaps
      const nhbQuarters = Array.from(new Set(nhbSorted.map((r) => r.observation_quarter))).sort();
      const byIndex = new Map<string, Map<string, MarketBenchmarkOut>>();
      for (const r of nhbSorted) {
        const qMap = byIndex.get(r.index_name) ?? new Map<string, MarketBenchmarkOut>();
        qMap.set(r.observation_quarter, r);
        byIndex.set(r.index_name, qMap);
      }

      const nhbColors: Record<string, string> = {
        'NHB RESIDEX (HPI@Assessment)': '#1e3a5f',
        'NHB RESIDEX (HPI@Market)': '#0f766e',
      };

      const nhbChartTraces: TimeSeriesTrace[] = Array.from(byIndex.entries()).map(
        ([idxName, qMap]) => ({
          name: `${idxName} — Ghaziabad (City-Level)`,
          color: nhbColors[idxName] || '#1d4ed8',
          points: nhbQuarters.map((q) => {
            const row = qMap.get(q);
            return {
              x: q,
              y: row?.index_value ?? null,
              note: row
                ? `Area: ${row.geographic_area} (${row.geographic_resolution}) • Type: ${row.index_type} • Base: ${row.base_year}`
                : 'Missing quarter in source release (not imputed)',
            };
          }),
        }),
      );

      const rbiChartTraces: TimeSeriesTrace[] = rbiSorted.length
        ? [
            {
              name: 'RBI HPI — Delhi (City-Level Context Only)',
              color: '#7c3aed',
              points: rbiSorted.map((r) => ({
                x: r.observation_quarter,
                y: r.index_value ?? null,
                note: `Area: ${r.geographic_area} (${r.geographic_resolution}) • Type: ${r.index_type} • Base: ${r.base_year}`,
              })),
            },
          ]
        : [];

      const nhbAssessDesc = nhbSorted
        .filter((r) => r.index_name.includes('Assessment'))
        .slice(-1)[0];
      const nhbMarketDesc = nhbSorted
        .filter((r) => r.index_name.includes('Market'))
        .slice(-1)[0];
      const rbiLatest = rbiSorted.slice(-1)[0];

      return {
        nhbRows: nhb,
        rbiRows: rbi,
        nhbTraces: nhbChartTraces,
        rbiTraces: rbiChartTraces,
        latestNhbAssess: nhbAssessDesc,
        latestNhbMarket: nhbMarketDesc,
        latestRbi: rbiLatest,
      };
    }, [data]);

  const filteredTableRows = useMemo(() => {
    const all = data?.market_benchmarks ?? [];
    if (providerFilter === 'ALL') return all;
    return all.filter((b) => b.provider === providerFilter);
  }, [data, providerFilter]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    return Array.from(new Set(data.market_benchmarks.map((b) => b.source_dataset_code)));
  }, [data]);

  if (loading) return <LoadingState message="Loading publication-eligible market benchmarks…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load real estate market intelligence.'}
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <IndicatorHeader
          title={`Real Estate Market Intelligence — ${data.locality_name}`}
          metadata={data.metadata}
        />
        <Badge tone="unavailable">Growth Outlook ML (Phase 6) Deferred</Badge>
      </div>

      {/* Pillar separation + Publication gate banner */}
      <DisclosureBanner
        title="Separate Product Pillar & Publication Eligibility Enforcement"
        tone="warning"
        items={[
          'Real Estate Market Context is tracked separately from Current Neighbourhood Quality and Future Infrastructure Potential.',
          'Locality-level 99acres asking-price records and derived locality metrics remain withheld (SOURCE_NOT_CLEARED) at the repository/policy layer until commercial redistribution rights are verified.',
          'XGBoost + SHAP real-estate appreciation modeling is reserved for Phase 6; no unvalidated appreciation forecast or growth score is generated here.',
        ]}
      />

      {/* Explicit Locality-level asking price gate card */}
      {data.eligible_locality_observations.length === 0 ? (
        <UnavailableState
          indicatorName={`Locality-Level Asking Prices (${data.locality_name})`}
          statusLabel={data.locality_prices_status}
          reason={data.locality_prices_reason}
        />
      ) : (
        <Card title="Publication-Cleared Locality Price Observations">
          <p className="text-xs text-slate-600">
            {data.eligible_locality_observations.length} publication-eligible rows loaded.
          </p>
        </Card>
      )}

      {/* Benchmark KPI cards keeping Ghaziabad vs Delhi strictly distinct */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card
          title="NHB RESIDEX (HPI@Assessment)"
          subtitle="Ghaziabad City-Level • Base: 2017-18=100"
          action={<Badge tone="high">Ghaziabad City</Badge>}
        >
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {latestNhbAssess?.index_value != null ? latestNhbAssess.index_value.toFixed(2) : '—'}
          </p>
          <p className="text-xs text-slate-600 mt-1">
            Latest quarter: <span className="font-mono">{latestNhbAssess?.observation_quarter || '—'}</span> •{' '}
            Valuation index (not INR/sq ft)
          </p>
        </Card>

        <Card
          title="NHB RESIDEX (HPI@Market)"
          subtitle="Ghaziabad City-Level • Base: 2017-18=100"
          action={<Badge tone="high">Ghaziabad City</Badge>}
        >
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {latestNhbMarket?.index_value != null ? latestNhbMarket.index_value.toFixed(2) : '—'}
          </p>
          <p className="text-xs text-slate-600 mt-1">
            Latest quarter: <span className="font-mono">{latestNhbMarket?.observation_quarter || '—'}</span> •{' '}
            Under-construction market survey
          </p>
        </Card>

        <Card
          title="RBI House Price Index (HPI)"
          subtitle="Delhi City-Level Context Only • Base: 2010-11=100"
          action={<Badge tone="info">Delhi Macro Only</Badge>}
        >
          <p className="text-2xl font-bold text-slate-900 tabular-nums">
            {latestRbi?.index_value != null ? latestRbi.index_value.toFixed(2) : '—'}
          </p>
          <p className="text-xs text-slate-600 mt-1">
            Latest quarter: <span className="font-mono">{latestRbi?.observation_quarter || '—'}</span> •{' '}
            Registered housing tx (Delhi only, not Ghaziabad)
          </p>
        </Card>
      </div>

      {/* Historical Plotly Charts (Kept separate because base years and cities differ!) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <Card
          title="NHB RESIDEX Historical Series — Ghaziabad (City-Level)"
          subtitle="Geographic Scope: Ghaziabad City • Base Year: 2017-18=100 • Missing trailing quarters in HPI@Market are preserved as gaps."
          action={<Badge tone="high">Ghaziabad</Badge>}
        >
          {nhbTraces.length > 0 ? (
            <TimeSeriesChart
              unit="Index (2017-18=100)"
              series={nhbTraces}
              showRangeSelector={false}
              height={320}
            />
          ) : (
            <EmptyState
              title="No NHB RESIDEX benchmarks"
              description="No Ghaziabad NHB benchmark rows were returned."
            />
          )}
        </Card>

        <Card
          title="RBI HPI Historical Series — Delhi (City-Level Macro Context)"
          subtitle="Geographic Scope: Delhi City (NOT Ghaziabad or locality prices) • Base Year: 2010-11=100 • Source: RBI Registered Housing Transactions."
          action={<Badge tone="info">Delhi Context</Badge>}
        >
          {rbiTraces.length > 0 ? (
            <TimeSeriesChart
              unit="Index (2010-11=100)"
              series={rbiTraces}
              showRangeSelector={false}
              height={320}
            />
          ) : (
            <EmptyState
              title="No RBI HPI benchmarks"
              description="No Delhi RBI HPI rows were returned."
            />
          )}
        </Card>
      </div>

      {/* Terminology & Phase 6 Infrastructure Backtest + Growth Outlook Separation */}
      <MarketTerminologyCard />

      <Card
        title="Historical Infrastructure Backtest (Phase 6 — Internal Research Summary)"
        subtitle="Pre-registered quasi-experimental evaluation of dated infrastructure milestones (independent of Phase 5 scoring)."
        action={<Badge tone="unavailable">Negative / Inconclusive</Badge>}
      >
        <div className="text-xs text-slate-700 space-y-2 leading-relaxed">
          <p>
            Official dated milestones (including <strong>INFRA-04</strong> Namo Bharat RRTS Priority Section,
            operational <code>2023-10-20</code>, and pre-2022 Metro/Expressway corridors) were evaluated in an internal
            Track B event-study and difference-in-differences backtest against <strong>NHB RESIDEX Ghaziabad</strong>.
          </p>
          <p className="text-slate-600">
            <strong>Finding:</strong> Pre-trend divergence and a spurious <code>+7.46 pp</code> pre-event placebo DID
            in <code>2022-Q4</code> fail parallel-trend diagnostics; post-operational DID estimates were negative
            (<code>-2.54 pp</code> to <code>-7.19 pp</code>). Proximity does <strong>not</strong> establish causal
            property appreciation. Restricted locality-level asking prices remain excluded under Track A.
          </p>
        </div>
      </Card>

      <Card
        title="Real Estate Growth Outlook (Phase 6 Experimental ML)"
        subtitle="Strict separation from Current Neighbourhood Quality and Future Infrastructure."
        action={<Badge tone="unavailable">ML Deferred (Gate 4)</Badge>}
      >
        <div className="text-xs text-slate-700 space-y-2 leading-relaxed">
          <p>
            Supervised ML model fitting (Ridge &amp; XGBoost) is <strong>formally deferred</strong> under
            pre-committed Gate 4 quantitative eligibility thresholds: the pilot dataset contains{' '}
            <strong>5 localities</strong>, <strong>19 complete quarters</strong>, and{' '}
            <strong>15 non-overlapping 4Q excess windows</strong> (below the minimum <code>10</code> localities,{' '}
            <code>20</code> quarters, <code>200</code> rows, and <code>50</code> non-overlapping window thresholds).
          </p>
          <p className="text-slate-600">
            In accordance with Phase 6 Gate 5, no numerical outlook, prediction gauge, or locality appreciation
            forecast is published. Simple internal baselines did not establish a reliable geographic signal.
          </p>
        </div>
      </Card>

      {/* Raw Publication-Eligible Benchmark Table */}
      <Card
        title={`Publication-Eligible Benchmark Observations (${filteredTableRows.length})`}
        subtitle={`NHB Ghaziabad: ${nhbRows.length} quarters • RBI Delhi: ${rbiRows.length} quarters • Source eligibility verified at repository layer.`}
      >
        <div className="space-y-4">
          <FilterBar>
            <span className="text-xs font-semibold text-slate-600">Filter Series Scope:</span>
            <Button
              size="sm"
              variant={providerFilter === 'ALL' ? 'primary' : 'secondary'}
              onClick={() => setProviderFilter('ALL')}
            >
              All Benchmarks ({data.market_benchmarks.length})
            </Button>
            <Button
              size="sm"
              variant={providerFilter === 'NHB' ? 'primary' : 'secondary'}
              onClick={() => setProviderFilter('NHB')}
            >
              NHB — Ghaziabad ({nhbRows.length})
            </Button>
            <Button
              size="sm"
              variant={providerFilter === 'RBI' ? 'primary' : 'secondary'}
              onClick={() => setProviderFilter('RBI')}
            >
              RBI — Delhi ({rbiRows.length})
            </Button>
          </FilterBar>

          {filteredTableRows.length > 0 ? (
            <DataTable<MarketBenchmarkOut>
              rowKey={(b, idx) =>
                `${b.provider}-${b.index_name}-${b.observation_quarter}-${idx}`
              }
              rows={filteredTableRows}
              columns={[
                { key: 'q', header: 'Quarter', render: (b) => <span className="font-mono">{b.observation_quarter}</span> },
                { key: 'prov', header: 'Provider', render: (b) => <span className="font-semibold">{b.provider}</span> },
                { key: 'idx', header: 'Index Name', render: (b) => b.index_name },
                {
                  key: 'geo',
                  header: 'Geographic Scope',
                  render: (b) => (
                    <Badge tone={b.geographic_area === 'Ghaziabad' ? 'high' : 'info'}>
                      {b.geographic_area} ({b.geographic_resolution})
                    </Badge>
                  ),
                },
                { key: 'type', header: 'Index Type', render: (b) => <span className="font-mono text-[11px]">{b.index_type}</span> },
                { key: 'base', header: 'Base Year', render: (b) => <span className="font-mono">{b.base_year}</span> },
                {
                  key: 'val',
                  header: 'Index Value',
                  align: 'right',
                  render: (b) => (b.index_value != null ? b.index_value.toFixed(2) : 'NULL'),
                },
                { key: 'ds', header: 'Dataset', render: (b) => <span className="font-mono text-[11px]">{b.source_dataset_code}</span> },
              ]}
            />
          ) : (
            <EmptyState
              title="No benchmark observations match this filter"
              description="Choose All Benchmarks to inspect NHB RESIDEX and RBI HPI rows."
            />
          )}
        </div>
      </Card>

      <EvidencePanel
        title="Real Estate Market Evidence & Publication Gate Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        measurementMethodology="Quarterly city-level housing indices published by NHB RESIDEX (Ghaziabad assessment/market survey, 2017-18=100) and RBI HPI (Delhi registered transactions, 2010-11=100). Locality-level 99acres asking prices remain excluded via PublicationPolicy."
        confidence="Conditional (City-Level Macro Context)"
        coverage={`${data.market_benchmarks.length} publication-eligible benchmark quarters; 0 locality asking-price rows exposed publicly`}
      />
    </div>
  );
};
