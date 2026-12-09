import React from 'react';

export const Footer: React.FC = () => (
  <footer className="bg-white border-t border-slate-200 py-5 text-xs text-slate-500">
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-2">
      <p>
        Neighbourhood Quality Score (Ghaziabad V1 Pilot) • Straight-line geodesic proximity ≠ travel time
      </p>
      <p className="text-[11px] text-slate-400">
        Data Attribution: © OpenStreetMap contributors (ODbL) • Copernicus Sentinel-2 • CPCB • NCRB • NHB/RBI
      </p>
    </div>
  </footer>
);
