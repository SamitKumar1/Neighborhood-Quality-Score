import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { Tabs, type TabItem } from '../../components/common/Tabs';
import { DataTable } from '../../components/tables/DataTable';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import type { SourceDatasetOut } from '../../types/api';
import { MethodologySection } from './MethodologySection';

const HUB_TABS: TabItem[] = [
  { id: 'sources', label: 'Data Source Registry' },
  { id: 'methodology', label: 'Methodology & Confidence' },
  { id: 'reports', label: 'Locality Reports (PDF)' },
];

export const SourcesPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>('sources');
  const { localities } = useLocalities();
  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getSources(signal),
    [],
  );

  if (loading) return <LoadingState message="Loading source registry metadata…" />;
  if (error || !data) {
    return <ErrorState message={error || 'Unable to load sources.'} onRetry={refetch} />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-slate-900">
            Sources, Licences and Attribution
          </h1>
          <p className="text-xs text-slate-500">
            Verify source provenance, open-data licences, third-party library notices, publication/ML eligibility, documented methodology, and exportable locality dossiers.
          </p>
        </div>
        <Link to="/methodology">
          <Button size="sm" variant="secondary">
            Standalone Methodology Page →
          </Button>
        </Link>
      </div>

      <DisclosureBanner title="Attribution & Licensing" items={data.disclosures} tone="info" />

      <Tabs items={HUB_TABS} activeId={activeTab} onChange={setActiveTab} />

      {activeTab === 'sources' && (
        <div className="space-y-6">
          <Card
            title={`Data Source Registry (${data.count} Datasets)`}
            subtitle="Tracks organization, resolution, temporal coverage, license terms, and three independent eligibility classifications."
          >
            <DataTable<SourceDatasetOut>
            rowKey={(r) => r.dataset_code}
            rows={data.datasets}
            columns={[
              {
                key: 'code',
                header: 'Dataset',
                render: (r) => (
                  <div>
                    <span className="font-mono font-semibold text-slate-900 block">
                      {r.dataset_code}
                    </span>
                    <span className="text-[11px] text-slate-500">{r.dataset_name}</span>
                  </div>
                ),
              },
              { key: 'org', header: 'Organization', render: (r) => r.organization },
              { key: 'res', header: 'Resolution', render: (r) => r.geographic_resolution },
              {
                key: 'temp',
                header: 'Temporal Coverage',
                render: (r) => r.temporal_coverage || '—',
              },
              {
                key: 'pub',
                header: 'Publication Gate',
                render: (r) => (
                  <Badge
                    tone={
                      r.publication_eligibility === 'gated_pending_licensing'
                        ? 'low'
                        : 'high'
                    }
                  >
                    {r.publication_eligibility}
                  </Badge>
                ),
              },
              {
                key: 'score',
                header: 'Scoring Elig.',
                render: (r) => r.scoring_eligibility,
              },
              {
                key: 'ml',
                header: 'ML Eligibility',
                render: (r) => (
                  <div>
                    <span className="font-medium">{r.ml_eligibility}</span>
                    {r.ml_eligibility_reason && (
                      <p className="text-[11px] text-slate-500 max-w-xs">
                        {r.ml_eligibility_reason}
                      </p>
                    )}
                  </div>
                ),
              },
            ]}
          />
          </Card>

          <Card
            title="Licences, Terms &amp; Third-Party Notices"
            subtitle="Distinguishes confirmed open-data permissions from gated or restricted sources."
          >
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-slate-700 leading-relaxed">
              <div className="rounded-lg border border-slate-200 p-3 space-y-1">
                <p className="font-semibold text-slate-900">OpenStreetMap (ODbL 1.0)</p>
                <p>
                  Locality reference points, education facilities, healthcare facilities, green
                  spaces, transit stations, and road corridors are derived from OpenStreetMap data
                  (© OpenStreetMap contributors), licensed under the Open Database License (ODbL).
                  Derivatives must preserve attribution and share-alike obligations where applicable.
                </p>
              </div>
              <div className="rounded-lg border border-slate-200 p-3 space-y-1">
                <p className="font-semibold text-slate-900">Copernicus Sentinel-2 (ESA)</p>
                <p>
                  Post-monsoon NDVI green-cover metrics use Copernicus Sentinel-2 imagery processed
                  under the European Union Copernicus Sentinel Data Terms (free, full, and open
                  access with attribution: &ldquo;Contains modified Copernicus Sentinel data&rdquo;).
                </p>
              </div>
              <div className="rounded-lg border border-slate-200 p-3 space-y-1">
                <p className="font-semibold text-slate-900">Government &amp; Public Institutional Sources</p>
                <p>
                  <strong>Confirmed Public/Research Use:</strong> CPCB / data.gov.in (Government
                  Open Data License — India, attribution required), NCRB / UP Police district
                  aggregates (public statistical releases, district-level only), NHB RESIDEX &amp;
                  RBI HPI (public city-level indices), and NCRTC / DMRC official milestone releases.
                  <br />
                  <strong>Unresolved / Restricted:</strong> <code>99acres_asking_prices_v1</code>{' '}
                  remains <code>gated_pending_licensing</code> and is excluded from public APIs
                  and exports.
                </p>
              </div>
              <div className="rounded-lg border border-slate-200 p-3 space-y-1">
                <p className="font-semibold text-slate-900">Map Tiles &amp; Software Libraries</p>
                <p>
                  <strong>Map Tiles:</strong> Configurable via <code>VITE_MAP_TILE_URL</code>{' '}
                  (defaults to OpenStreetMap raster tiles for local demo; hosted pilots must
                  comply with the tile provider&apos;s usage policy).
                  <br />
                  <strong>MapLibre GL JS:</strong> Licensed under BSD-3-Clause.
                  <br />
                  <strong>Plotly.js:</strong> Licensed under MIT License.
                </p>
              </div>
            </div>
          </Card>
        </div>
      )}

      {activeTab === 'methodology' && <MethodologySection />}

      {activeTab === 'reports' && (
        <Card
          title="Consolidated 15-Section Locality Reports (Print / PDF Ready)"
          subtitle="Each dossier excludes restricted 99acres data, preserves missingness, and retains full source attribution."
        >
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {localities.map((loc) => (
              <div
                key={loc.locality_code}
                className="rounded-xl border border-slate-200 bg-slate-50/60 p-4 space-y-2.5"
              >
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-bold text-slate-900">{loc.name}</h3>
                  <Badge
                    tone={
                      loc.coordinate_confidence === 'low' ? 'low' : 'high'
                    }
                  >
                    {loc.coordinate_confidence} conf.
                  </Badge>
                </div>
                <p className="text-xs text-slate-600">
                  {loc.city}, {loc.district}, {loc.state}
                </p>
                <Link to={`/report/${loc.locality_code}`} className="inline-block">
                  <Button size="sm" variant="primary">
                    Open Consolidated Report →
                  </Button>
                </Link>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
};
