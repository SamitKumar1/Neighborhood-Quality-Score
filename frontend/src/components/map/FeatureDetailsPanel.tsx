import React from 'react';
import type { SelectedMapFeature } from './mapLayers';
import { Badge } from '../common/Badge';
import { confidenceToTone } from '../../utils/confidence';

interface FeatureDetailsPanelProps {
  feature: SelectedMapFeature | null;
  selectedLocalityName?: string;
  onClear: () => void;
}

export const FeatureDetailsPanel: React.FC<FeatureDetailsPanelProps> = ({
  feature,
  selectedLocalityName,
  onClear,
}) => {
  if (!feature) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-4 text-xs text-slate-500">
        <p className="font-semibold text-slate-700 mb-1">Interactive Feature Inspector</p>
        <p>Click any facility, transit station, green space, or AQI monitor on the map to view backend distance, source, and limitations.</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl border border-[#1e3a5f]/30 p-4 space-y-2.5 text-xs shadow-xs">
      <div className="flex items-start justify-between gap-2">
        <div>
          <span className="text-[10px] uppercase tracking-wider font-semibold text-slate-400 block">
            {feature.category}
          </span>
          <h3 className="text-sm font-bold text-slate-900">{feature.name}</h3>
        </div>
        <button
          type="button"
          onClick={onClear}
          className="text-slate-400 hover:text-slate-700 px-1.5 py-0.5 cursor-pointer"
          aria-label="Close feature details"
        >
          ✕
        </button>
      </div>

      <dl className="space-y-1.5 pt-1 border-t border-slate-100">
        <div className="flex justify-between gap-2">
          <dt className="text-slate-500">Category / Type</dt>
          <dd className="font-medium text-slate-800">{feature.facilityType}</dd>
        </div>
        {feature.status && (
          <div className="flex justify-between gap-2">
            <dt className="text-slate-500">Lifecycle Status</dt>
            <dd className="font-semibold text-slate-800 capitalize">{feature.status}</dd>
          </div>
        )}
        {feature.associatedLocality && (
          <div className="flex justify-between gap-2">
            <dt className="text-slate-500">Associated Locality</dt>
            <dd className="font-medium text-slate-800">{feature.associatedLocality}</dd>
          </div>
        )}
        {(feature.distanceKm !== undefined || feature.layerId === 'future_infra') && (
          <div className="flex justify-between gap-2">
            <dt className="text-slate-500">
              Distance {selectedLocalityName ? `(${selectedLocalityName})` : ''}
            </dt>
            <dd className="font-bold text-[#1e3a5f] tabular-nums">
              {feature.distanceKm !== null && feature.distanceKm !== undefined
                ? `${feature.distanceKm.toFixed(3)} km`
                : 'NULL (DPR pending)'}
            </dd>
          </div>
        )}
        {feature.associationMethod && (
          <div className="flex justify-between gap-2">
            <dt className="text-slate-500">Association Method</dt>
            <dd className="font-mono text-[11px] text-slate-700 text-right">
              {feature.associationMethod}
            </dd>
          </div>
        )}
        {feature.coordinates && (
          <div className="flex justify-between gap-2">
            <dt className="text-slate-500">Coordinates</dt>
            <dd className="font-mono text-slate-700 tabular-nums">
              {feature.coordinates[1].toFixed(5)}, {feature.coordinates[0].toFixed(5)}
            </dd>
          </div>
        )}
        <div className="flex justify-between gap-2">
          <dt className="text-slate-500">Source</dt>
          <dd className="text-slate-700 text-right">{feature.source}</dd>
        </div>
        {feature.confidence && (
          <div className="flex justify-between items-center gap-2">
            <dt className="text-slate-500">Confidence</dt>
            <dd>
              <Badge tone={confidenceToTone(feature.confidence)}>
                {feature.confidence}
              </Badge>
            </dd>
          </div>
        )}
      </dl>

      {feature.limitations.length > 0 && (
        <ul className="text-[11px] text-amber-900 bg-amber-50 border border-amber-200 rounded-lg p-2.5 list-disc list-inside space-y-0.5">
          {feature.limitations.map((lim, i) => (
            <li key={i}>{lim}</li>
          ))}
        </ul>
      )}
    </div>
  );
};
