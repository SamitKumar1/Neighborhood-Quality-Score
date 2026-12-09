import React, { useMemo, useState } from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { FilterBar } from '../../components/common/FilterBar';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { IndicatorHeader } from '../../components/indicators/IndicatorHeader';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import type { FutureProjectRegistryItemOut } from '../../types/api';
import { FutureProjectCard } from './FutureProjectCard';
import { FutureProjectDetailDrawer } from './FutureProjectDetailDrawer';

const STATUS_FILTER_OPTIONS = [
  { id: '', label: 'All Future Statuses' },
  { id: 'proposed', label: 'Proposed' },
  { id: 'approved', label: 'Approved' },
  { id: 'under_construction', label: 'Under Construction' },
];

export const FutureInfrastructurePage: React.FC = () => {
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [includeOperational, setIncludeOperational] = useState<boolean>(false);
  const [selectedProject, setSelectedProject] =
    useState<FutureProjectRegistryItemOut | null>(null);

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      apiClient.getFutureInfrastructureRegistry(
        {
          status: statusFilter || undefined,
          include_operational: includeOperational,
        },
        signal,
      ),
    [statusFilter, includeOperational],
  );

  const { futureProjects, operationalBaseline } = useMemo(() => {
    const all = data?.projects ?? [];
    return {
      futureProjects: all.filter((p) => p.status.toLowerCase() !== 'operational'),
      operationalBaseline: all.filter((p) => p.status.toLowerCase() === 'operational'),
    };
  }, [data]);

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    const codes = new Set<string>();
    for (const p of data.projects) {
      codes.add(p.source_dataset_code);
      p.associated_localities.forEach((a) => codes.add(a.source_dataset_code));
    }
    return Array.from(codes);
  }, [data]);

  if (loading) return <LoadingState message="Loading future infrastructure project register…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load future infrastructure projects.'}
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <IndicatorHeader
            title="Future Infrastructure & Development Intelligence"
            metadata={data.metadata}
          />
          <p className="text-xs text-slate-500">
            Verified lifecycle tracking from <code className="font-mono">infrastructure_projects</code> and{' '}
            <code className="font-mono">project_locality_impact</code>.
          </p>
        </div>
        <Badge tone="unavailable">No Future Infrastructure Score Approved</Badge>
      </div>

      <DisclosureBanner
        title="Mandatory Separation & Methodology Safeguards"
        tone="warning"
        items={[
          'Proposed, announced, and under-construction developments are strictly separated from operational transit and excluded from any Current Quality Score.',
          'No numerical Future Infrastructure Score or ranking is calculated or shown until scoring methodology is formally approved.',
          'A project listed in project_locality_impact is NOT assumed automatically beneficial merely because a corridor crosses or nears a locality; alignment/DPR status and confidence are explicitly preserved.',
        ]}
      />

      <FilterBar>
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-semibold text-slate-600 mr-1">Lifecycle Filter:</span>
          {STATUS_FILTER_OPTIONS.map((opt) => (
            <Button
              key={opt.id || 'all'}
              size="sm"
              variant={statusFilter === opt.id ? 'primary' : 'secondary'}
              onClick={() => setStatusFilter(opt.id)}
            >
              {opt.label}
            </Button>
          ))}
        </div>

        <label className="ml-auto flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
          <input
            type="checkbox"
            checked={includeOperational}
            onChange={(e) => setIncludeOperational(e.target.checked)}
            disabled={Boolean(statusFilter)}
            className="rounded border-slate-300 text-[#1e3a5f]"
          />
          <span>Show Operational Baseline Register Separately (INFRA-01..07)</span>
        </label>
      </FilterBar>

      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-bold text-slate-900">
            Proposed &amp; Future Infrastructure Projects ({futureProjects.length})
          </h2>
          <span className="text-xs text-slate-500">
            Status categories reflect official government/authority disclosures only
          </span>
        </div>

        {futureProjects.length > 0 ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {futureProjects.map((project) => (
              <FutureProjectCard
                key={project.project_code}
                project={project}
                onInspect={setSelectedProject}
              />
            ))}
          </div>
        ) : (
          <Card>
            <EmptyState
              title="No future projects match the selected lifecycle status"
              description="Currently only INFRA-08 and INFRA-09 have verified records in 'proposed' status (no verified 'approved' or 'under_construction' future proposals exist in V1)."
            />
          </Card>
        )}
      </section>

      {includeOperational && operationalBaseline.length > 0 && (
        <section className="space-y-3 pt-4 border-t border-slate-200">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-sm font-bold text-slate-900">
                Operational Baseline Register (INFRA-01..07) — Separate Reference Only
              </h2>
              <p className="text-xs text-slate-500">
                Completed projects already reflected in Operational Transit; displayed separately to preserve lifecycle history.
              </p>
            </div>
            <Badge tone="high">Operational Baseline</Badge>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {operationalBaseline.map((project) => (
              <FutureProjectCard
                key={project.project_code}
                project={project}
                onInspect={setSelectedProject}
              />
            ))}
          </div>
        </section>
      )}

      <EvidencePanel
        title="Future Infrastructure Registry Evidence & Provenance"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        measurementMethodology="Many-to-many project lifecycle tracking (infrastructure_projects + project_locality_impact). Distance calculations are suppressed (NULL) for corridors lacking verified DPR geometry."
        confidence="Conditional (Pending DPR & Sanction)"
        coverage={`${futureProjects.length} future project(s) with verified registry status`}
      />

      <FutureProjectDetailDrawer
        project={selectedProject}
        onClose={() => setSelectedProject(null)}
      />
    </div>
  );
};
