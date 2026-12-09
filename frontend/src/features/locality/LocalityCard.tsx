import React from 'react';
import { Link } from 'react-router-dom';
import type { LocalitySummary } from '../../types/api';
import { Badge, type BadgeTone } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { confidenceToTone } from '../../utils/confidence';

interface LocalityCardProps {
  locality: LocalitySummary;
  selected?: boolean;
  onSelect?: (locality: LocalitySummary) => void;
}

const DOMAIN_LABELS: Record<string, string> = {
  aqi: 'AQI',
  education: 'Schools',
  healthcare: 'Healthcare',
  green_cover: 'Green Cover',
  transit: 'Transit',
  crime: 'Crime (Macro)',
  property_prices: 'Prices (Gated)',
  water: 'Water',
  power: 'Power',
};

function availabilityTone(status: string): BadgeTone {
  if (status.startsWith('available')) return 'high';
  if (status === 'macro_context_only') return 'info';
  if (status === 'not_published_pending_licensing') return 'medium';
  return 'unavailable';
}

export const LocalityCard: React.FC<LocalityCardProps> = ({
  locality,
  selected = false,
  onSelect,
}) => {
  const entries = Object.entries(locality.data_availability);
  const availableCount = entries.filter(([, v]) => v.startsWith('available')).length;
  const macroCount = entries.filter(([, v]) => v === 'macro_context_only').length;
  const unavailableCount = entries.length - availableCount - macroCount;
  const isLowConfidence = locality.coordinate_confidence.toLowerCase() === 'low';

  return (
    <article
      className={`rounded-xl border bg-white p-5 transition-all flex flex-col justify-between gap-4 ${
        selected
          ? 'border-[#1e3a5f] ring-2 ring-[#1e3a5f]/15 shadow-sm'
          : 'border-slate-200 hover:border-slate-300 shadow-xs'
      }`}
    >
      <div className="space-y-3">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-slate-900">{locality.name}</h3>
            <p className="text-xs text-slate-500">
              {locality.city}, {locality.district}, {locality.state}
            </p>
          </div>
          <Badge
            tone={confidenceToTone(locality.coordinate_confidence)}
            title="Coordinate reference confidence from validated_localities.json"
          >
            {locality.coordinate_confidence.toUpperCase()} Confidence
          </Badge>
        </div>

        <div className="rounded-lg bg-slate-50 border border-slate-200 p-3 text-[11px] space-y-1.5">
          <div className="flex justify-between gap-2">
            <span className="text-slate-500">Reference Point</span>
            <span className="font-mono text-slate-800 tabular-nums">
              {locality.latitude.toFixed(5)}, {locality.longitude.toFixed(5)}
            </span>
          </div>
          <div className="flex justify-between gap-2">
            <span className="text-slate-500">Reference Type</span>
            <span className="text-slate-700 font-medium">{locality.reference_point_type}</span>
          </div>
          <div className="flex justify-between gap-2">
            <span className="text-slate-500">Boundary Polygons</span>
            <span className="text-slate-700 font-medium">
              {locality.boundary_availability_status}
            </span>
          </div>
          <div className="flex justify-between gap-2">
            <span className="text-slate-500">Indicator Coverage</span>
            <span className="text-slate-800 font-semibold tabular-nums">
              {availableCount}/{entries.length} spatial • {macroCount} macro • {unavailableCount} gated/unavail.
            </span>
          </div>
        </div>

        {isLowConfidence && (
          <div className="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-[11px] text-rose-900">
            <span className="font-semibold">Low Geographic Confidence:</span> Proxy station coordinate only — not an authoritative locality centroid or municipal boundary.
          </div>
        )}

        {locality.limitations && (
          <p className="text-[11px] text-slate-500 leading-relaxed line-clamp-3">
            {locality.limitations}
          </p>
        )}

        <div className="flex flex-wrap gap-1.5">
          {entries.map(([key, status]) => (
            <Badge key={key} tone={availabilityTone(status)} title={`${key}: ${status}`}>
              {DOMAIN_LABELS[key] || key}
            </Badge>
          ))}
        </div>
      </div>

      <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap gap-1.5">
          <Link to={`/locality/${locality.locality_code}`}>
            <Button variant="primary" size="sm">
              Overview
            </Button>
          </Link>
          <Link to={`/map?locality=${locality.locality_code}`}>
            <Button variant="secondary" size="sm">
              Map
            </Button>
          </Link>
          <Link to={`/locality/${locality.locality_code}?tab=aqi`}>
            <Button variant="secondary" size="sm">
              Indicators
            </Button>
          </Link>
          <Link to={`/compare?ids=${locality.locality_code}`}>
            <Button variant="ghost" size="sm">
              Compare
            </Button>
          </Link>
        </div>
        {onSelect && (
          <Button
            variant="ghost"
            size="sm"
            onClick={() => onSelect(locality)}
          >
            {selected ? 'Focused' : 'Focus'}
          </Button>
        )}
      </div>
    </article>
  );
};
