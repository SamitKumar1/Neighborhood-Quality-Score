import React from 'react';
import { MAP_LAYERS } from './mapLayers';

export const MapLegend: React.FC = () => (
  <div className="bg-white rounded-xl border border-slate-200 p-4 space-y-2.5">
    <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
      Map Legend
    </h3>
    <div className="grid grid-cols-1 gap-1.5 text-[11px] text-slate-600">
      <div className="flex items-center gap-2">
        <span className="w-3 h-3 rounded-full bg-[#1e3a5f] ring-2 ring-[#1e3a5f]/30 shrink-0" />
        <span>Canonical Locality Reference Point (No ward polygon in V1)</span>
      </div>
      <div className="flex items-center gap-2">
        <span className="w-3 h-3 rounded-full bg-rose-600 border-2 border-dashed border-rose-800 shrink-0" />
        <span>Low-Confidence Proxy Point (Mohan Nagar)</span>
      </div>
      {MAP_LAYERS.map((l) => (
        <div key={l.id} className="flex items-center gap-2">
          <span
            className="w-3 h-3 shrink-0"
            style={{
              borderRadius: l.shape === 'circle' ? '9999px' : '2px',
              backgroundColor:
                l.shape === 'line' || l.shape === 'dashed' ? 'transparent' : l.color,
              borderTop: l.shape === 'line' ? `3px solid ${l.color}` : undefined,
              border: l.shape === 'dashed' ? `2px dashed ${l.color}` : undefined,
              height: l.shape === 'line' ? '3px' : '12px',
            }}
          />
          <span>{l.label}</span>
        </div>
      ))}
    </div>
    <p className="text-[10px] text-slate-400 pt-1 border-t border-slate-100">
      Crime statistics are district/metro-city macro context only and are never plotted as locality pins.
    </p>
  </div>
);
