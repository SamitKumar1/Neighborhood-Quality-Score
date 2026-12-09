import React, { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useLocalities } from '../../hooks/useLocalities';
import type { LocalitySummary } from '../../types/api';
import { Badge } from '../../components/common/Badge';
import { confidenceToTone } from '../../utils/confidence';

interface LocalitySearchProps {
  placeholder?: string;
  onSelect?: (locality: LocalitySummary) => void;
  compact?: boolean;
}

export const LocalitySearch: React.FC<LocalitySearchProps> = ({
  placeholder = 'Search NCR pilot localities (e.g. Vasundhara, Vaishali, Mohan Nagar)…',
  onSelect,
  compact = false,
}) => {
  const { localities, loading, error } = useLocalities();
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(0);
  const [invalidQuery, setInvalidQuery] = useState<string | null>(null);
  const navigate = useNavigate();

  const normalized = query.trim().toLowerCase();

  const matches = useMemo(() => {
    if (!normalized) return localities;
    return localities.filter(
      (loc) =>
        loc.name.toLowerCase().includes(normalized) ||
        loc.locality_code.toLowerCase().includes(normalized) ||
        loc.district.toLowerCase().includes(normalized),
    );
  }, [localities, normalized]);

  const selectLocality = (loc: LocalitySummary) => {
    setInvalidQuery(null);
    setOpen(false);
    setQuery(compact ? '' : loc.name);
    if (onSelect) {
      onSelect(loc);
    } else {
      navigate(`/locality/${loc.locality_code}`);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!normalized) return;
    const exact = localities.find(
      (l) =>
        l.locality_code.toLowerCase() === normalized ||
        l.name.toLowerCase() === normalized,
    );
    const chosen = exact ?? (matches.length === 1 ? matches[0] : matches[activeIndex]);
    if (chosen) {
      selectLocality(chosen);
    } else {
      setInvalidQuery(query.trim());
      setOpen(true);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (!open && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
      setOpen(true);
      return;
    }
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setActiveIndex((i) => Math.min(i + 1, Math.max(matches.length - 1, 0)));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActiveIndex((i) => Math.max(i - 1, 0));
    } else if (e.key === 'Escape') {
      setOpen(false);
    }
  };

  return (
    <div className="relative w-full">
      <form onSubmit={handleSubmit} role="search" aria-label="Locality search">
        <div className="relative flex items-center">
          <input
            type="search"
            value={query}
            disabled={loading || Boolean(error)}
            onFocus={() => setOpen(true)}
            onBlur={() => setTimeout(() => setOpen(false), 150)}
            onChange={(e) => {
              setQuery(e.target.value);
              setInvalidQuery(null);
              setActiveIndex(0);
              setOpen(true);
            }}
            onKeyDown={handleKeyDown}
            placeholder={
              loading
                ? 'Loading localities from API…'
                : error
                  ? 'Locality search unavailable (API offline)'
                  : placeholder
            }
            aria-label="Search supported NCR localities"
            aria-expanded={open}
            aria-autocomplete="list"
            className={`w-full bg-white border border-slate-300 rounded-lg text-slate-900 placeholder:text-slate-400 focus:outline-hidden focus:ring-2 focus:ring-[#1e3a5f]/30 focus:border-[#1e3a5f] disabled:bg-slate-100 disabled:cursor-not-allowed ${
              compact ? 'px-3 py-1.5 text-xs' : 'px-4 py-2.5 text-sm'
            }`}
          />
        </div>
      </form>

      {invalidQuery && (
        <p className="mt-1.5 text-xs text-rose-700" role="alert">
          “{invalidQuery}” is not one of the {localities.length} supported V1 pilot localities.
        </p>
      )}

      {open && !loading && !error && (
        <div
          role="listbox"
          className="absolute left-0 right-0 mt-1.5 bg-white border border-slate-200 rounded-xl shadow-lg z-40 max-h-80 overflow-y-auto divide-y divide-slate-100"
        >
          {matches.length === 0 ? (
            <div className="p-4 text-xs text-slate-600">
              <p className="font-semibold text-slate-800">No matching locality found</p>
              <p className="mt-0.5 text-slate-500">
                Only the {localities.length} canonical Ghaziabad V1 pilot localities are currently supported.
              </p>
            </div>
          ) : (
            matches.map((loc, idx) => (
              <button
                key={loc.locality_code}
                type="button"
                role="option"
                aria-selected={idx === activeIndex}
                onMouseDown={(e) => {
                  e.preventDefault();
                  selectLocality(loc);
                }}
                className={`w-full text-left px-4 py-2.5 flex items-center justify-between gap-3 transition-colors cursor-pointer ${
                  idx === activeIndex ? 'bg-slate-100' : 'hover:bg-slate-50'
                }`}
              >
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-slate-900 truncate">{loc.name}</p>
                  <p className="text-[11px] text-slate-500 truncate">
                    {loc.city}, {loc.district} • {loc.latitude.toFixed(4)}, {loc.longitude.toFixed(4)}
                  </p>
                  {loc.coordinate_confidence === 'low' && (
                    <p className="text-[10px] text-rose-700 mt-0.5">
                      Low-confidence proxy point (not an authoritative boundary)
                    </p>
                  )}
                </div>
                <Badge tone={confidenceToTone(loc.coordinate_confidence)}>
                  {loc.coordinate_confidence}
                </Badge>
              </button>
            ))
          )}
        </div>
      )}
    </div>
  );
};
