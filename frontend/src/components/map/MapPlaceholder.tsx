import React from 'react';
import { Badge } from '../common/Badge';

interface MapPlaceholderProps {
  localityName?: string;
  latitude?: number;
  longitude?: number;
  confidence?: string;
}

export const MapPlaceholder: React.FC<MapPlaceholderProps> = ({
  localityName,
  latitude,
  longitude,
  confidence,
}) => (
  <div className="w-full h-72 rounded-xl border-2 border-dashed border-slate-300 bg-slate-100/70 flex flex-col items-center justify-center p-6 text-center">
    <p className="text-sm font-semibold text-slate-700">Interactive Map Canvas (MapLibre GL JS)</p>
    <p className="text-xs text-slate-500 mt-1 max-w-md">
      Interactive locality boundaries, facilities, green spaces, and transit layers will render here in Task 4.2.
    </p>
    {localityName && latitude !== undefined && longitude !== undefined && (
      <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
        <Badge tone="info">
          {localityName}: {latitude.toFixed(5)}, {longitude.toFixed(5)}
        </Badge>
        {confidence && <Badge tone="neutral">Confidence: {confidence}</Badge>}
      </div>
    )}
  </div>
);
