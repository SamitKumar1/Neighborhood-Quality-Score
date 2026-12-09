import React, { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import { BackendStatus } from './BackendStatus';
import { LocalitySearch } from '../../features/locality/LocalitySearch';

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', end: true },
  { to: '/scoring', label: 'Quality Score', end: false },
  { to: '/map', label: 'Map', end: false },
  { to: '/future-infrastructure', label: 'Future Infra', end: false },
  { to: '/real-estate', label: 'Real Estate', end: false },
  { to: '/compare', label: 'Compare', end: false },
  { to: '/sources', label: 'Reports & Sources', end: false },
];

export const Header: React.FC = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `px-2.5 py-1.5 rounded-md text-xs font-medium transition-colors whitespace-nowrap ${
      isActive
        ? 'bg-slate-100 text-[#1e3a5f] font-semibold'
        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
    }`;

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-3">
        <div className="flex items-center gap-3 shrink-0">
          <Link to="/" className="flex items-center gap-2" onClick={() => setMobileMenuOpen(false)}>
            <span className="w-8 h-8 rounded-lg bg-[#1e3a5f] text-white flex items-center justify-center text-sm font-bold">
              NQ
            </span>
            <div className="leading-tight">
              <span className="text-sm font-bold text-slate-900 tracking-tight block">
                NeighbourhoodIQ
              </span>
              <span className="text-[10px] text-slate-500 uppercase tracking-wider block">
                NCR Homebuyer Intelligence
              </span>
            </div>
          </Link>
        </div>

        <div className="hidden lg:block max-w-xs w-full">
          <LocalitySearch compact placeholder="Jump to locality…" />
        </div>

        <nav className="hidden md:flex items-center gap-1 lg:gap-1.5 overflow-x-auto">
          {NAV_ITEMS.map((item) => (
            <NavLink key={item.to} to={item.to} end={item.end} className={linkClass}>
              {item.label}
            </NavLink>
          ))}
          <div className="ml-1 hidden xl:block shrink-0">
            <BackendStatus />
          </div>
        </nav>

        <div className="flex md:hidden items-center gap-2">
          <BackendStatus />
          <button
            type="button"
            onClick={() => setMobileMenuOpen((prev) => !prev)}
            className="inline-flex items-center justify-center rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
            aria-expanded={mobileMenuOpen}
            aria-label="Toggle navigation menu"
          >
            {mobileMenuOpen ? 'Close' : 'Menu'}
          </button>
        </div>
      </div>

      {mobileMenuOpen && (
        <div className="md:hidden border-t border-slate-200 bg-white px-4 py-3 space-y-3 shadow-sm">
          <LocalitySearch
            compact
            placeholder="Search NCR locality…"
            onSelect={() => setMobileMenuOpen(false)}
          />
          <nav className="grid grid-cols-2 gap-1.5">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                onClick={() => setMobileMenuOpen(false)}
                className={linkClass}
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
      )}
    </header>
  );
};
