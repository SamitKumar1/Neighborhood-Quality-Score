import React from 'react';
import { MAP_LAYERS, type MapLayerId } from './mapLayers';

interface MapLayerControlsProps {
  visibleLayers: Record<MapLayerId, boolean>;
  counts: Partial<Record<MapLayerId, number>>;
  onToggle: (id: MapLayerId) => void;
}

export const MapLayerControls: React.FC<MapLayerControlsProps> = ({
  visibleLayers,
  counts,
  onToggle,
}) => (
  <div className="bg-white rounded-xl border border-slate-200 p-4 space-y-2.5">
    <div className="flex items-center justify-between">
      <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
        Map Layers
      </h3>
      <span className="text-[10px] text-slate-400">Toggle independently</span>
    </div>
    <div className="space-y-1.5">
      {MAP_LAYERS.map((layer) => {
        const checked = visibleLayers[layer.id];
        const count = counts[layer.id];
        return (
          <label
            key={layer.id}
            className="flex items-center justify-between gap-2 px-2 py-1.5 rounded-lg hover:bg-slate-50 cursor-pointer text-xs"
          >
            <span className="flex items-center gap-2 min-w-0">
              <input
                type="checkbox"
                checked={checked}
                onChange={() => onToggle(layer.id)}
                className="rounded border-slate-300 text-[#1e3a5f] focus:ring-[#1e3a5f]"
              />
              <span
                className="w-2.5 h-2.5 shrink-0 rounded-full"
                style={{
                  backgroundColor: layer.shape === 'dashed' ? 'transparent' : layer.color,
                  border: layer.shape === 'dashed' ? `2px dashed ${layer.color}` : 'none',
                }}
              />
              <span className="text-slate-700 truncate">{layer.label}</span>
            </span>
            {count !== undefined && (
              <span className="text-[11px] font-mono text-slate-500 tabular-nums shrink-0">
                {count}
              </span>
            )}
          </label>
        );
      })}
    </div>
  </div>
);
