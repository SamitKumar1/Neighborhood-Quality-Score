import React, { useMemo } from 'react';
import type { Data, Layout } from 'plotly.js-dist-min';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { PlotlyChart } from '../../components/charts/PlotlyChart';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';

interface ScoreExplainabilityPanelProps {
  localityCode: string;
}

export const ScoreExplainabilityPanel: React.FC<ScoreExplainabilityPanelProps> = ({
  localityCode,
}) => {
  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getLocalityCurrentScore(localityCode, signal),
    [localityCode],
  );

  const domainBarData = useMemo<Data[]>(() => {
    if (!data) return [];
    const doms = [...data.domains].reverse();
    return [
      {
        type: 'bar',
        orientation: 'h',
        name: 'Domain Score (0–100)',
        y: doms.map((d) => `${d.domain_name} (${Math.round(d.effective_weight * 100)}%)`),
        x: doms.map((d) => d.raw_score ?? null),
        marker: { color: '#1e3a5f' },
        hovertemplate: '%{y}<br>Normalized Domain Score: %{x:.1f}/100<extra></extra>',
      },
      {
        type: 'bar',
        orientation: 'h',
        name: 'Weighted Contribution (pts)',
        y: doms.map((d) => `${d.domain_name} (${Math.round(d.effective_weight * 100)}%)`),
        x: doms.map((d) => d.weighted_contribution ?? null),
        marker: { color: '#0ea5e9' },
        hovertemplate: '%{y}<br>Weighted Contribution: %{x:.2f} pts<extra></extra>',
      },
    ];
  }, [data]);

  const indicatorBarData = useMemo<Data[]>(() => {
    if (!data) return [];
    const inds = data.domains.flatMap((d) => d.indicators).reverse();
    return [
      {
        type: 'bar',
        orientation: 'h',
        name: 'Normalized Indicator (0–100)',
        y: inds.map((i) => `${i.indicator_id}: ${i.name}`),
        x: inds.map((i) => i.normalized_value ?? null),
        marker: { color: '#0f766e' },
        hovertemplate: '%{y}<br>Normalized: %{x:.1f}/100<extra></extra>',
      },
      {
        type: 'bar',
        orientation: 'h',
        name: 'Weighted Contribution (pts)',
        y: inds.map((i) => `${i.indicator_id}: ${i.name}`),
        x: inds.map((i) => i.weighted_contribution ?? null),
        marker: { color: '#f59e0b' },
        hovertemplate: '%{y}<br>Contribution: %{x:.2f} pts<extra></extra>',
      },
    ];
  }, [data]);

  const scenarioData = useMemo<Data[]>(() => {
    if (!data) return [];
    return [
      {
        type: 'bar',
        x: data.scenarios.map((s) => `${s.scenario_id}: ${s.scenario_name}`),
        y: data.scenarios.map((s) => s.rounded_score ?? null),
        marker: {
          color: data.scenarios.map((s) => (s.scenario_id === 'S0' ? '#1e3a5f' : '#64748b')),
        },
        hovertemplate: '%{x}<br>Scenario Score: %{y}/100<extra></extra>',
      },
    ];
  }, [data]);

  const domainLayout = useMemo<Partial<Layout>>(
    () => ({
      barmode: 'group',
      margin: { l: 195, r: 20, t: 24, b: 40 },
      xaxis: { range: [0, 100], title: { text: 'Score / Weighted Points' }, gridcolor: '#f1f5f9' },
      legend: { orientation: 'h', y: -0.22 },
    }),
    [],
  );

  const indicatorLayout = useMemo<Partial<Layout>>(
    () => ({
      barmode: 'group',
      margin: { l: 255, r: 20, t: 24, b: 40 },
      xaxis: { range: [0, 100], title: { text: 'Normalized Score / Weighted Pts' }, gridcolor: '#f1f5f9' },
      legend: { orientation: 'h', y: -0.22 },
    }),
    [],
  );

  const scenarioLayout = useMemo<Partial<Layout>>(
    () => ({
      margin: { l: 48, r: 20, t: 24, b: 80 },
      yaxis: { range: [0, 100], title: { text: 'Score (0–100)' }, gridcolor: '#f1f5f9' },
    }),
    [],
  );

  if (loading) return <LoadingState message="Computing V0.1 Current Quality Score & explanations…" />;
  if (error || !data) {
    return <ErrorState message={error || 'Unable to load scoring breakdown.'} onRetry={refetch} />;
  }

  const allIndicators = data.domains.flatMap((d) => d.indicators);

  return (
    <div className="space-y-6">
      <DisclosureBanner
        title={data.display_label}
        tone={data.publication_state === 'SCORE_AVAILABLE' ? 'info' : 'warning'}
        items={[
          data.explanation.mandatory_scope_disclosure,
          `${data.weight_label} • Methodology ${data.methodology_version} • score_as_of_date ${data.score_as_of_date}`,
          data.sensitivity_range_label,
        ]}
      />

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card title="Current Quality Score (V1)">
          {data.central_score !== null && data.central_score !== undefined ? (
            <div>
              <p className="text-3xl font-bold text-slate-900 tabular-nums">
                {data.central_score}
                <span className="text-sm font-normal text-slate-500"> / 100</span>
              </p>
              <p className="text-xs font-semibold text-slate-700 mt-1">
                Sensitivity range: {data.sensitivity_min}–{data.sensitivity_max}
              </p>
              <p className="text-[11px] text-slate-500 mt-1">
                Scenario sensitivity range (not a statistical CI)
              </p>
            </div>
          ) : (
            <p className="text-sm font-semibold text-rose-700">SCORE SUPPRESSED</p>
          )}
        </Card>

        <Card title="Quality Tier & State">
          <div className="space-y-2">
            <Badge tone={data.publication_state === 'SCORE_AVAILABLE' ? 'high' : 'medium'}>
              {data.publication_state}
            </Badge>
            <p className="text-sm font-semibold text-slate-900">
              Tier: {data.score_tier || 'Suppressed'}
            </p>
            <p className="text-xs text-slate-500">
              Coordinate confidence: {data.coordinate_confidence}
            </p>
          </div>
        </Card>

        <Card title="Domain & Indicator Coverage">
          <p className="text-xl font-bold text-slate-900 tabular-nums">
            {data.coverage.available_domain_count} / {data.coverage.total_v1_domains} domains
          </p>
          <p className="text-xs text-slate-600 mt-1">
            {data.coverage.available_indicator_count} / {data.coverage.total_v1_indicators} V1 indicators ({data.coverage.domain_coverage_pct}%)
          </p>
          <p className="text-[11px] text-slate-500 mt-1">
            Renormalized: {data.coverage.renormalization_applied ? 'Yes' : 'No'}
          </p>
        </Card>

        <Card title="Excluded / Unavailable Domains">
          <ul className="space-y-1 text-[11px] text-slate-600">
            <li><strong>Water:</strong> Unavailable (not 0)</li>
            <li><strong>Power:</strong> Unavailable (not 0)</li>
            <li><strong>Crime:</strong> District/city context only</li>
            <li><strong>Real Estate:</strong> Prohibited &amp; gated</li>
            <li><strong>Future Infra:</strong> Numerical score suppressed</li>
          </ul>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card
          title="Domain Scores & Weighted Contributions"
          subtitle="Normalized domain scores (0–100) and weighted contributions summing to central score"
        >
          <PlotlyChart data={domainBarData} layout={domainLayout} height={310} />
        </Card>

        <Card
          title="Approved Scenario Sensitivity (S0–S4)"
          subtitle="Range across central (S0), equal weights (S1), env-tilted (S2), access-tilted (S3), and spatial proxy (S4)"
        >
          <PlotlyChart data={scenarioData} layout={scenarioLayout} height={310} />
        </Card>
      </div>

      <Card
        title="Indicator Contributions Breakdown"
        subtitle="Normalized indicator values (0–100) and effective weighted contributions"
      >
        <PlotlyChart data={indicatorBarData} layout={indicatorLayout} height={340} />
      </Card>

      <Card
        title="Full Indicator Audit & Provenance Table"
        subtitle="Every raw value, unit, observation period, source, geographic resolution, weight, and limitation"
      >
        <div className="overflow-x-auto">
          <table className="min-w-full text-xs text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200 text-slate-600">
                <th className="py-2 pr-3">Indicator</th>
                <th className="py-2 pr-3">Raw Value</th>
                <th className="py-2 pr-3">Normalized</th>
                <th className="py-2 pr-3">Weight</th>
                <th className="py-2 pr-3">Contrib</th>
                <th className="py-2 pr-3">Period &amp; Resolution</th>
                <th className="py-2 pr-3">Source &amp; Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {allIndicators.map((ind) => (
                <tr key={ind.indicator_id} className="align-top">
                  <td className="py-2 pr-3 font-medium text-slate-900">
                    <div>{ind.indicator_id}</div>
                    <div className="text-[11px] text-slate-500">{ind.name}</div>
                  </td>
                  <td className="py-2 pr-3 tabular-nums">
                    {ind.raw_measurement !== null && ind.raw_measurement !== undefined
                      ? `${ind.raw_measurement.toFixed(2)} ${ind.unit}`
                      : ind.missingness_status || 'Unavailable'}
                  </td>
                  <td className="py-2 pr-3 tabular-nums font-semibold">
                    {ind.normalized_value !== null && ind.normalized_value !== undefined
                      ? ind.normalized_value.toFixed(1)
                      : '—'}
                  </td>
                  <td className="py-2 pr-3 tabular-nums">{(ind.effective_weight * 100).toFixed(2)}%</td>
                  <td className="py-2 pr-3 tabular-nums">
                    {ind.weighted_contribution !== null && ind.weighted_contribution !== undefined
                      ? ind.weighted_contribution.toFixed(2)
                      : '—'}
                  </td>
                  <td className="py-2 pr-3 text-[11px] text-slate-600">
                    <div>{ind.observation_period}</div>
                    <div>{ind.geographic_resolution}</div>
                  </td>
                  <td className="py-2 pr-3 text-[11px] text-slate-600">
                    <div>{ind.source_dataset_id} ({ind.validation_status})</div>
                    {ind.limitations[0] && (
                      <div className="text-slate-500 mt-0.5">{ind.limitations[0]}</div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
};
