import React from 'react';
import { Link } from 'react-router-dom';

export const Footer: React.FC = () => (
  <footer className="bg-white border-t border-slate-200 py-5 text-xs text-slate-500">
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-2">
      <p>
        Neighbourhood Quality Score (Ghaziabad V1 Pilot) • Straight-line geodesic proximity ≠ travel time
      </p>
      <div className="flex flex-wrap items-center gap-3 text-[11px] text-slate-500">
        <span>
          © OpenStreetMap contributors (ODbL) • Copernicus Sentinel-2 • CPCB • NCRB • NHB/RBI
        </span>
        <span className="text-slate-300">|</span>
        <Link to="/sources" className="hover:text-slate-800 hover:underline">
          Sources &amp; Licences
        </Link>
        <Link to="/changelog" className="hover:text-slate-800 hover:underline">
          Data Changelog
        </Link>
        <Link to="/report-issue" className="hover:text-slate-800 hover:underline">
          Report a Data Issue
        </Link>
        <Link to="/terms" className="hover:text-slate-800 hover:underline">
          Terms &amp; Disclaimer
        </Link>
        <Link to="/privacy" className="hover:text-slate-800 hover:underline">
          Privacy Note
        </Link>
      </div>
    </div>
  </footer>
);
