import React from 'react';
import { Badge, type BadgeTone } from '../common/Badge';

interface IndicatorSummaryCardProps {
  title: string;
  statusLabel: string;
  statusTone?: BadgeTone;
  primaryValue: string;
  unit?: string;
  secondaryDetails?: { label: string; value: string }[];
  observationPeriod: string;
  source: string;
  geographicResolution: string;
  confidence: string;
  coverage: string;
  limitations: string;
  action?: React.ReactNode;
}

export const IndicatorSummaryCard: React.FC<IndicatorSummaryCardProps> = ({
  title,
  statusLabel,
  statusTone = 'high',
  primaryValue,
  unit,
  secondaryDetails = [],
  observationPeriod,
  source,
  geographicResolution,
  confidence,
  coverage,
  limitations,
  action,
}) => (
  <article className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs flex flex-col justify-between gap-4">
    <div className="space-y-3">
      <div className="flex items-start justify-between gap-2">
        <h3 className="text-sm font-bold text-slate-900">{title}</h3>
        <Badge tone={statusTone}>{statusLabel}</Badge>
      </div>

      <div className="flex items-baseline gap-2">
        <span className="text-2xl font-extrabold text-[#1e3a5f] tabular-nums">
          {primaryValue}
        </span>
        {unit && <span className="text-xs font-medium text-slate-500">{unit}</span>}
      </div>

      {secondaryDetails.length > 0 && (
        <div className="grid grid-cols-2 gap-2 pt-1">
          {secondaryDetails.map((d) => (
            <div
              key={d.label}
              className="rounded-lg bg-slate-50 border border-slate-100 px-2.5 py-1.5"
            >
              <span className="text-[10px] text-slate-500 block">{d.label}</span>
              <span className="text-xs font-semibold text-slate-800 tabular-nums">
                {d.value}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>

    <div className="pt-3 border-t border-slate-100 text-[11px] space-y-1">
      <div className="flex justify-between gap-2">
        <span className="text-slate-400">Observation Period</span>
        <span className="text-slate-700 font-medium text-right">{observationPeriod}</span>
      </div>
      <div className="flex justify-between gap-2">
        <span className="text-slate-400">Source</span>
        <span className="text-slate-700 font-medium text-right">{source}</span>
      </div>
      <div className="flex justify-between gap-2">
        <span className="text-slate-400">Geo Resolution</span>
        <span className="text-slate-700 font-medium text-right">{geographicResolution}</span>
      </div>
      <div className="flex justify-between gap-2">
        <span className="text-slate-400">Confidence / Coverage</span>
        <span className="text-slate-700 font-medium text-right">
          {confidence} • {coverage}
        </span>
      </div>
      <p className="text-[10px] text-slate-500 pt-1 leading-snug">{limitations}</p>
      {action && <div className="pt-2">{action}</div>}
    </div>
  </article>
);
