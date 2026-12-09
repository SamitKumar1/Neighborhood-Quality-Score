import React from 'react';
import { Link } from 'react-router-dom';
import { Drawer } from '../../components/common/Drawer';
import { Badge } from '../../components/common/Badge';
import type { FutureProjectRegistryItemOut } from '../../types/api';
import { confidenceToTone } from '../../utils/confidence';
import {
  formatProjectStatus,
  formatVerificationDate,
  projectStatusToTone,
} from './statusUtils';

interface FutureProjectDetailDrawerProps {
  project: FutureProjectRegistryItemOut | null;
  onClose: () => void;
}

export const FutureProjectDetailDrawer: React.FC<FutureProjectDetailDrawerProps> = ({
  project,
  onClose,
}) => {
  return (
    <Drawer
      open={Boolean(project)}
      title={project ? `${project.project_code} — ${project.name}` : 'Project Details'}
      onClose={onClose}
    >
      {project && (
        <div className="space-y-4 text-xs text-slate-700">
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone={projectStatusToTone(project.status)}>
              Status: {formatProjectStatus(project.status)}
            </Badge>
            <Badge tone="info">{project.infrastructure_type}</Badge>
            {project.excluded_from_current_score && (
              <Badge tone="unavailable">Excluded from Current Score</Badge>
            )}
          </div>

          {project.description && (
            <p className="text-slate-600 leading-relaxed">{project.description}</p>
          )}

          <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-[11px] text-amber-900 space-y-1">
            <p className="font-semibold">Future Infrastructure Evidence & Score Policy</p>
            <p>
              No numerical Future Infrastructure Score is generated. Association in{' '}
              <code className="font-mono">project_locality_impact</code> records proximity/corridor assessment only and must not be assumed automatically beneficial without approved alignment &amp; DPR evidence.
            </p>
          </div>

          <div className="space-y-2 pt-2 border-t border-slate-100">
            <h3 className="font-semibold text-slate-900">Lifecycle &amp; Provenance</h3>
            <dl className="space-y-1.5">
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Announced Date</dt>
                <dd className="font-mono">{project.announcement_date || 'NULL'}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Approval Date</dt>
                <dd className="font-mono">{project.approval_date || 'Pending / NULL'}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Construction Start</dt>
                <dd className="font-mono">{project.construction_start_date || 'Pending / NULL'}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Expected Operational</dt>
                <dd className="font-mono">{project.expected_operational_date || 'Pending / NULL'}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Actual Operational</dt>
                <dd className="font-mono">{project.actual_operational_date || 'NULL'}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Last Verified</dt>
                <dd className="font-mono">{formatVerificationDate(project.last_verified_at)}</dd>
              </div>
              <div className="flex justify-between gap-2">
                <dt className="text-slate-500">Source Dataset</dt>
                <dd className="font-mono">{project.source_dataset_code}</dd>
              </div>
              {project.source_url && (
                <div className="flex justify-between gap-2">
                  <dt className="text-slate-500">Official Reference</dt>
                  <dd>
                    <a
                      href={project.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-[#1e3a5f] hover:underline"
                    >
                      {project.source_url}
                    </a>
                  </dd>
                </div>
              )}
            </dl>
          </div>

          <div className="space-y-2.5 pt-2 border-t border-slate-100">
            <h3 className="font-semibold text-slate-900">
              Locality Associations ({project.associated_localities.length})
            </h3>
            {project.associated_localities.map((assoc) => (
              <div
                key={assoc.locality_code}
                className="rounded-lg border border-slate-200 bg-slate-50 p-3 space-y-1.5"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-slate-900">{assoc.locality_name}</span>
                  <Badge tone={confidenceToTone(assoc.impact_confidence)}>
                    Confidence: {assoc.impact_confidence}
                  </Badge>
                </div>
                <p className="text-[11px] text-slate-600">
                  Distance:{' '}
                  <strong className="font-mono">
                    {assoc.distance_km != null ? `${assoc.distance_km} km` : 'NULL (DPR pending)'}
                  </strong>{' '}
                  • Method: <code className="font-mono">{assoc.distance_method}</code>
                </p>
                <p className="text-[11px] text-slate-600">
                  Association Type: <strong>{assoc.impact_type}</strong> • Source:{' '}
                  <code className="font-mono">{assoc.source_dataset_code}</code>
                </p>
                {assoc.impact_description && (
                  <p className="text-[11px] text-slate-600 italic">{assoc.impact_description}</p>
                )}
                <div className="pt-1 flex gap-3 text-[11px]">
                  <Link
                    to={`/locality/${assoc.locality_code}?tab=future-infra`}
                    className="text-[#1e3a5f] font-medium hover:underline"
                  >
                    Locality Future Tab →
                  </Link>
                  <Link
                    to={`/map?locality=${assoc.locality_code}`}
                    className="text-[#1e3a5f] font-medium hover:underline"
                  >
                    Inspect on Map →
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </Drawer>
  );
};
