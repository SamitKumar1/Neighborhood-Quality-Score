import React, { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { Drawer } from '../../components/common/Drawer';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { IndicatorHeader } from '../../components/indicators/IndicatorHeader';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import type { FutureProjectOut } from '../../types/api';
import { confidenceToTone } from '../../utils/confidence';
import {
  formatProjectStatus,
  formatVerificationDate,
  projectStatusToTone,
} from './statusUtils';

interface LocalityFutureInfrastructureDashboardProps {
  localityCode: string;
}

export const LocalityFutureInfrastructureDashboard: React.FC<
  LocalityFutureInfrastructureDashboardProps
> = ({ localityCode }) => {
  const [selectedProject, setSelectedProject] = useState<FutureProjectOut | null>(null);

  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getLocalityFutureInfrastructure(localityCode, signal),
    [localityCode],
  );
  const assessmentQ = useApiQuery(
    (signal) => apiClient.getFutureInfrastructureAssessment(localityCode, signal),
    [localityCode],
  );

  const datasetCodes = useMemo(() => {
    if (!data) return [];
    const codes = new Set<string>();
    data.projects.forEach((p) => {
      codes.add(p.source_dataset_code);
      if (p.impact_source_dataset_code) codes.add(p.impact_source_dataset_code);
    });
    return Array.from(codes);
  }, [data]);

  if (loading) return <LoadingState message="Loading locality future infrastructure associations…" />;
  if (error || !data) {
    return (
      <ErrorState
        message={error || 'Unable to load future infrastructure projects for locality.'}
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <IndicatorHeader
          title={`Future Infrastructure Associations — ${data.locality_name}`}
          confidence={data.coordinate_confidence}
          metadata={data.metadata}
        />
        <Link to="/future-infrastructure">
          <Button size="sm" variant="secondary">
            Open Full NCR Future Register →
          </Button>
        </Link>
      </div>

      <DisclosureBanner
        title="Proposed Projects Excluded from Current Quality Score & Transit"
        tone="warning"
        items={[
          'All projects below have verified non-operational status (proposed / pending DPR) and do NOT contribute to operational transit proximity or any Current Quality Score.',
          'No numerical Future Infrastructure Score is computed. Proximity or project association does not assume guaranteed locality benefit.',
        ]}
      />

      {assessmentQ.data && (
        <Card
          title="Future Infrastructure Assessment Status (Categorical)"
          subtitle={`Assessment type: ${assessmentQ.data.assessment_type.toUpperCase()} • Methodology ${assessmentQ.data.methodology_version}`}
          action={<Badge tone="medium">Gate Failed — Numerical Score Suppressed</Badge>}
        >
          <div className="space-y-2 text-xs text-slate-700">
            <p className="font-semibold text-slate-900">
              {assessmentQ.data.categorical_status}
            </p>
            <p className="text-slate-600">{assessmentQ.data.reason}</p>
            <p className="text-[11px] text-slate-500">
              Inventory coverage: {assessmentQ.data.project_inventory_coverage.total_unique_future_projects} unique proposed projects (
              {assessmentQ.data.project_inventory_coverage.operational_excluded_count} operational excluded;{' '}
              {assessmentQ.data.project_inventory_coverage.valid_project_geometries} verified GIS geometries).
            </p>
          </div>
        </Card>
      )}

      {data.projects.length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {data.projects.map((proj) => (
            <Card
              key={proj.project_code}
              title={proj.name}
              subtitle={`${proj.project_code} • ${proj.infrastructure_type}`}
              action={
                <Badge tone={projectStatusToTone(proj.status)}>
                  {formatProjectStatus(proj.status)}
                </Badge>
              }
              className="border-dashed border-slate-300"
            >
              <div className="space-y-3 text-xs text-slate-700">
                {proj.description && (
                  <p className="text-slate-600 leading-relaxed">{proj.description}</p>
                )}

                <dl className="grid grid-cols-2 gap-2.5 pt-2 border-t border-slate-100">
                  <div>
                    <dt className="text-[11px] font-semibold text-slate-500">Distance &amp; Geometry</dt>
                    <dd className="text-slate-800 mt-0.5 font-mono text-[11px]">
                      {proj.distance_km != null ? `${proj.distance_km} km` : 'NULL (DPR pending)'} •{' '}
                      {proj.has_verified_geometry ? 'Verified GIS' : 'No GIS geometry'}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-[11px] font-semibold text-slate-500">Association Method</dt>
                    <dd className="text-slate-800 mt-0.5">
                      <code className="font-mono text-[11px]">{proj.distance_method}</code> ({proj.impact_type})
                    </dd>
                  </div>
                  <div>
                    <dt className="text-[11px] font-semibold text-slate-500">Timeline Milestones</dt>
                    <dd className="text-slate-800 mt-0.5 font-mono text-[11px]">
                      Announced: {proj.announcement_date || '—'} • Expected:{' '}
                      {proj.expected_operational_date || 'Pending DPR'}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-[11px] font-semibold text-slate-500">Association Confidence</dt>
                    <dd className="mt-0.5 flex items-center gap-2">
                      <Badge tone={confidenceToTone(proj.impact_confidence)}>
                        {proj.impact_confidence}
                      </Badge>
                      <span className="text-[11px] text-slate-500">
                        Verified {formatVerificationDate(proj.impact_verified_at || proj.last_verified_at)}
                      </span>
                    </dd>
                  </div>
                </dl>

                {proj.impact_description && (
                  <p className="rounded bg-slate-50 border border-slate-200 px-3 py-2 text-[11px] text-slate-600">
                    <strong>Association Evidence:</strong> {proj.impact_description}
                  </p>
                )}

                <div className="pt-1 flex items-center justify-between gap-2">
                  <span className="text-[11px] font-mono text-slate-500">
                    Sources: {proj.source_dataset_code}
                    {proj.impact_source_dataset_code ? ` + ${proj.impact_source_dataset_code}` : ''}
                  </span>
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() => setSelectedProject(proj)}
                  >
                    Inspect Evidence
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      ) : (
        <Card>
          <EmptyState
            title="No future infrastructure projects linked"
            description={`No proposed or under-construction projects are currently linked to ${data.locality_name}.`}
          />
        </Card>
      )}

      <EvidencePanel
        title="Locality Future Infrastructure Evidence Panel"
        metadata={data.metadata}
        datasetCodes={datasetCodes}
        measurementMethodology="Many-to-many project-to-locality linkage preserving unconfirmed corridor geometry and DPR approval status."
        confidence={data.coordinate_confidence}
        coverage={`${data.projects.length} associated non-operational project(s)`}
      />

      <Drawer
        open={Boolean(selectedProject)}
        title={
          selectedProject
            ? `${selectedProject.project_code} — ${selectedProject.name}`
            : 'Project Evidence'
        }
        onClose={() => setSelectedProject(null)}
      >
        {selectedProject && (
          <div className="space-y-3 text-xs text-slate-700">
            <div className="flex flex-wrap gap-2">
              <Badge tone={projectStatusToTone(selectedProject.status)}>
                {formatProjectStatus(selectedProject.status)}
              </Badge>
              <Badge tone="info">{selectedProject.infrastructure_type}</Badge>
              <Badge tone="unavailable">Excluded from Current Score</Badge>
            </div>
            {selectedProject.description && (
              <p className="text-slate-600 leading-relaxed">{selectedProject.description}</p>
            )}
            <dl className="space-y-1.5 pt-2 border-t border-slate-100">
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Associated Locality</dt>
                <dd className="font-medium">{data.locality_name}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Distance</dt>
                <dd className="font-mono">
                  {selectedProject.distance_km != null
                    ? `${selectedProject.distance_km} km`
                    : 'NULL (DPR pending)'}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Association Method</dt>
                <dd className="font-mono">{selectedProject.distance_method}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Project Verified</dt>
                <dd className="font-mono">
                  {formatVerificationDate(selectedProject.last_verified_at)}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Association Verified</dt>
                <dd className="font-mono">
                  {formatVerificationDate(selectedProject.impact_verified_at)}
                </dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Register Dataset</dt>
                <dd className="font-mono">{selectedProject.source_dataset_code}</dd>
              </div>
              {selectedProject.impact_source_dataset_code && (
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-500">Impact Dataset</dt>
                  <dd className="font-mono">{selectedProject.impact_source_dataset_code}</dd>
                </div>
              )}
              {selectedProject.source_url && (
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-500">Official Source</dt>
                  <dd>
                    <a
                      href={selectedProject.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-[#1e3a5f] hover:underline"
                    >
                      {selectedProject.source_url}
                    </a>
                  </dd>
                </div>
              )}
            </dl>
            {selectedProject.impact_description && (
              <div className="rounded-lg bg-amber-50 border border-amber-200 p-3 text-[11px] text-amber-900">
                {selectedProject.impact_description}
              </div>
            )}
          </div>
        )}
      </Drawer>
    </div>
  );
};
