import React from 'react';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import type { FutureProjectRegistryItemOut } from '../../types/api';
import {
  formatProjectStatus,
  formatVerificationDate,
  projectStatusToTone,
} from './statusUtils';

interface FutureProjectCardProps {
  project: FutureProjectRegistryItemOut;
  onInspect: (project: FutureProjectRegistryItemOut) => void;
}

export const FutureProjectCard: React.FC<FutureProjectCardProps> = ({
  project,
  onInspect,
}) => {
  const isOperational = project.status.toLowerCase() === 'operational';

  return (
    <Card
      title={project.name}
      subtitle={`${project.project_code} • Category: ${project.infrastructure_type}`}
      action={
        <Badge tone={projectStatusToTone(project.status)}>
          {formatProjectStatus(project.status)}
        </Badge>
      }
      className={isOperational ? 'border-emerald-200' : 'border-dashed border-slate-300'}
    >
      <div className="space-y-3 text-xs text-slate-700">
        {project.description && (
          <p className="text-slate-600 leading-relaxed">{project.description}</p>
        )}

        <dl className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-2 border-t border-slate-100">
          <div>
            <dt className="text-[11px] font-semibold text-slate-500">Project Location & GIS</dt>
            <dd className="text-slate-800 mt-0.5">
              {project.has_verified_geometry
                ? 'Verified corridor GIS geometry'
                : 'No verified GIS geometry (alignment/DPR pending)'}
            </dd>
          </div>
          <div>
            <dt className="text-[11px] font-semibold text-slate-500">Documented Timeline</dt>
            <dd className="text-slate-800 mt-0.5 font-mono text-[11px]">
              Announced: {project.announcement_date || '—'} • Expected:{' '}
              {project.expected_operational_date || 'Pending DPR'}
              {project.actual_operational_date ? ` • Actual: ${project.actual_operational_date}` : ''}
            </dd>
          </div>
          <div>
            <dt className="text-[11px] font-semibold text-slate-500">Source & Verification Date</dt>
            <dd className="text-slate-800 mt-0.5">
              <span className="font-mono text-[11px]">{project.source_dataset_code}</span> • Verified{' '}
              <span className="font-mono text-[11px]">
                {formatVerificationDate(project.last_verified_at)}
              </span>
            </dd>
          </div>
          <div>
            <dt className="text-[11px] font-semibold text-slate-500">Evidence Quality</dt>
            <dd className="text-slate-800 mt-0.5">
              {isOperational
                ? 'Official operational milestone register'
                : 'Official proposal register + sample DPR impact links (conditional)'}
            </dd>
          </div>
        </dl>

        <div className="pt-2 border-t border-slate-100 space-y-1.5">
          <p className="text-[11px] font-semibold text-slate-500">
            Associated Pilot Localities ({project.associated_localities.length})
          </p>
          <div className="flex flex-wrap gap-1.5">
            {project.associated_localities.map((loc) => (
              <Badge key={loc.locality_code} tone="neutral">
                {loc.locality_name}
                {loc.distance_km != null ? ` (${loc.distance_km} km)` : ' (DPR pending)'}
              </Badge>
            ))}
          </div>
        </div>

        <div className="pt-2 flex flex-wrap items-center justify-between gap-2">
          <div className="text-[11px] text-slate-500">
            {project.excluded_from_current_score
              ? 'Excluded from Current Quality Score • No Future Score computed'
              : 'Operational baseline asset'}
          </div>
          <div className="flex items-center gap-2">
            {project.source_url && (
              <a
                href={project.source_url}
                target="_blank"
                rel="noreferrer"
                className="text-[11px] font-medium text-[#1e3a5f] hover:underline"
              >
                Official Source ↗
              </a>
            )}
            <Button size="sm" variant="secondary" onClick={() => onInspect(project)}>
              Inspect Project Details
            </Button>
          </div>
        </div>
      </div>
    </Card>
  );
};
