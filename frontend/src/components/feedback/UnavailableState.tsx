import React from 'react';
import { Badge } from '../common/Badge';

interface UnavailableStateProps {
  indicatorName: string;
  statusLabel?: string;
  reason: string;
}

export const UnavailableState: React.FC<UnavailableStateProps> = ({
  indicatorName,
  statusLabel = 'Unavailable in V1',
  reason,
}) => (
  <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50/80 p-5">
    <div className="flex items-center justify-between gap-2">
      <h3 className="text-sm font-semibold text-slate-800">{indicatorName}</h3>
      <Badge tone="unavailable">{statusLabel}</Badge>
    </div>
    <p className="text-xs text-slate-600 mt-2 leading-relaxed">{reason}</p>
    <p className="text-[11px] text-slate-400 mt-2">
      Missing indicators are never imputed as zero.
    </p>
  </div>
);
