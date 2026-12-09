import React from 'react';

interface FilterBarProps {
  children: React.ReactNode;
  className?: string;
}

export const FilterBar: React.FC<FilterBarProps> = ({ children, className = '' }) => (
  <div
    className={`flex flex-wrap items-center gap-3 p-3 rounded-lg bg-slate-50 border border-slate-200 ${className}`}
  >
    {children}
  </div>
);
