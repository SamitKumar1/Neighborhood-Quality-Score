import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
import type { Data, Layout } from 'plotly.js-dist-min';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { PlotlyChart } from '../../components/charts/PlotlyChart';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';

export const ScoringDiagnosticsPage: React.FC = () => {
  const scoresQ = useApiQuery((signal) => apiClient.getAllCurrentScores(signal), []);
  const sensQ = useApiQuery((signal) => apiClient.getSensitivityAnalysis(signal), []);
  const geoQ = useApiQuery((signal) => apiClient.getGeographicUncertainty(signal), []);

  const rangeChartData = useMemo<Data[]>(() => {
    if (!scoresQ.data) return [];
    const sorted = [...scoresQ.data].sort(
      (a, b) => (b.central_score ?? 0) - (a.central_score ?? 0),
    );
    return [
      {
        type: 'scatter',
        mode: 'markers',
        name: 'Central Score (S0)',
        x: sorted.map((s) => s.locality_name),
        y: sorted.map((s) => s.central_score ?? 0),
        error_y: {
          type: 'data',
          symmetric: false,
          array: sorted.map((s) => (s.sensitivity_max ?? 0) - (s.central_score ?? 0)),
          arrayminus: sorted.map((s) => (s.central_score ?? 0) - (s.sensitivity_min ?? 0)),
          color: '#1e3a5f',
          thickness: 2,
          width: 8,
        },
        marker: { color: '#1e3a5f', size: 11 },
        hovertemplate:
          '%{x}<br>Central Score: %{y}<br>(Bars show min–max across S0–S4 scenarios, NOT a statistical CI)<extra></extra>',
      },
    ];
  }, [scoresQ.data]);

  const heatmapData = useMemo<Data[]>(() => {
    if (!sensQ.data) return [];
    const locs = sensQ.data.localities;
    return [
      {
        type: 'heatmap',
        x: ['Rank #1', 'Rank #2', 'Rank #3', 'Rank #4', 'Rank #5'],
        y: locs.map((l) => l.locality_name),
        z: locs.map((l) => [
          l.rank_frequencies.rank_1 ?? 0,
          l.rank_frequencies.rank_2 ?? 0,
          l.rank_frequencies.rank_3 ?? 0,
          l.rank_frequencies.rank_4 ?? 0,
          l.rank_frequencies.rank_5 ?? 0,
        ]),
        colorscale: 'Blues',
        hovertemplate: '%{y} — %{x}: %{z} of scenarios<extra></extra>',
      },
    ];
  }, [sensQ.data]);

  const geoChartData = useMemo<Data[]>(() => {
    if (!geoQ.data) return [];
    return [
      {
        type: 'bar',
        name: 'Min Perturbed Score',
        x: geoQ.data.map((g) => `${g.locality_name} (r=${g.uncertainty_radius_km} km)`),
        y: geoQ.data.map((g) => g.score_min),
        marker: { color: '#94a3b8' },
      },
      {
        type: 'bar',
        name: 'Unperturbed Reference',
        x: geoQ.data.map((g) => `${g.locality_name} (r=${g.uncertainty_radius_km} km)`),
        y: geoQ.data.map((g) => g.unperturbed_score_exact),
        marker: { color: '#1e3a5f' },
      },
      {
        type: 'bar',
        name: 'Max Perturbed Score',
        x: geoQ.data.map((g) => `${g.locality_name} (r=${g.uncertainty_radius_km} km)`),
        y: geoQ.data.map((g) => g.score_max),
        marker: { color: '#0ea5e9' },
      },
    ];
  }, [geoQ.data]);

  const rangeLayout = useMemo<Partial<Layout>>(
    () => ({
      margin: { l: 50, r: 20, t: 24, b: 48 },
      yaxis: { range: [0, 100], title: { text: 'Score (0–100)' }, gridcolor: '#f1f5f9' },
    }),
    [],
  );

  const heatmapLayout = useMemo<Partial<Layout>>(
    () => ({
      margin: { l: 110, r: 20, t: 24, b: 48 },
    }),
    [],
  );

  const geoLayout = useMemo<Partial<Layout>>(
    () => ({
      barmode: 'group',
      margin: { l: 50, r: 20, t: 24, b: 60 },
      yaxis: { range: [0, 100], title: { text: 'Perturbed Score (0–100)' }, gridcolor: '#f1f5f9' },
      legend: { orientation: 'h', y: -0.25 },
    }),
    [],
  );

  if (scoresQ.loading || sensQ.loading || geoQ.loading) {
    return <LoadingState message="Running V0.1 sensitivity & geographic uncertainty diagnostics…" />;
  }

  if (scoresQ.error || !scoresQ.data || sensQ.error || !sensQ.data) {
    return (
      <ErrorState
        message={scoresQ.error || sensQ.error || 'Unable to load scoring diagnostics.'}
        onRetry={() => {
          scoresQ.refetch();
          sensQ.refetch();
        }}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-slate-900">
            Current Neighbourhood Quality Score — V1 Diagnostics &amp; Explainability
          </h1>
          <p className="text-xs text-slate-500">
            Air Quality, Green Environment, Education, Healthcare and Operational Transit • Methodology{' '}
            {sensQ.data.methodology_version}
          </p>
        </div>
        <Link to="/methodology">
          <Button size="sm" variant="secondary">
            Methodology &amp; Limitations →
          </Button>
        </Link>
      </div>

      <DisclosureBanner
        title="Scope, Weighting & Sensitivity Range Disclosure"
        tone="info"
        items={[
          'Water availability and power reliability are not included in the V1 score because validated locality-level data and methodology are not yet available.',
          'Weights are V1 survey/literature-informed weights (Option 2 literature priors). Displayed [min–max] bars are scenario sensitivity ranges across approved methodology assumptions, NOT statistical confidence intervals.',
          'Future Infrastructure Potential is assessed separately and numerically suppressed (data-sufficiency gate failed: 2/10 projects).',
        ]}
      />

      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        {scoresQ.data
          .slice()
          .sort((a, b) => (b.central_score ?? 0) - (a.central_score ?? 0))
          .map((loc) => (
            <Card key={loc.locality_code} title={loc.locality_name}>
              <p className="text-2xl font-bold text-slate-900 tabular-nums">
                {loc.central_score ?? '—'}
                <span className="text-xs font-normal text-slate-500"> / 100</span>
              </p>
              <p className="text-xs font-semibold text-slate-700 mt-1">
                Range: {loc.sensitivity_min}–{loc.sensitivity_max} ({loc.score_tier})
              </p>
              <div className="mt-2 flex flex-wrap gap-1">
                <Badge tone={loc.publication_state === 'SCORE_AVAILABLE' ? 'high' : 'medium'}>
                  {loc.publication_state === 'SCORE_AVAILABLE' ? 'Available' : 'With Limitations'}
                </Badge>
              </div>
              <Link to={`/locality/${loc.locality_code}?tab=quality-score`} className="block mt-3">
                <Button size="sm" variant="secondary">
                  Inspect Breakdown →
                </Button>
              </Link>
            </Card>
          ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card
          title="Central Score & Scenario Sensitivity Ranges (S0–S4)"
          subtitle="Scenario sensitivity range across alternative weights, decay, and proxy assumptions (not a statistical CI)"
        >
          <PlotlyChart data={rangeChartData} layout={rangeLayout} height={320} />
        </Card>

        <Card
          title={`Ranking Stability Heatmap (${sensQ.data.scenario_count} Methodology Scenarios)`}
          subtitle="Frequency of Ranks #1–#5 across S0–S4, OAT +/-10% weights, intra-splits, and NDVI cap variations"
        >
          <PlotlyChart data={heatmapData} layout={heatmapLayout} height={320} />
        </Card>
      </div>

      {geoQ.data && geoQ.data.length > 0 && (
        <Card
          title="Geographic Uncertainty Propagation (N = 500 Monte Carlo WGS84 Perturbations)"
          subtitle="Seeded random perturbations inside 1.0 km (Mohan Nagar Low-confidence proxy) vs 0.5 km (Indirapuram, Pratap Vihar)"
        >
          <PlotlyChart data={geoChartData} layout={geoLayout} height={320} />
          <div className="mt-4 space-y-2 text-xs text-slate-700">
            {geoQ.data.map((g) => (
              <p key={g.locality_code}>
                <strong>{g.locality_name} (r={g.uncertainty_radius_km} km):</strong> {g.publication_implication}
              </p>
            ))}
          </div>
        </Card>
      )}

      <Card title="Sensitivity & Ranking Stability Findings">
        <ul className="list-disc list-inside space-y-1.5 text-xs text-slate-700">
          {sensQ.data.ranking_stability_notes.map((n, i) => (
            <li key={i}>{n}</li>
          ))}
          {sensQ.data.largest_weight_drivers.map((d, i) => (
            <li key={`d-${i}`}>{d}</li>
          ))}
        </ul>
      </Card>
    </div>
  );
};
