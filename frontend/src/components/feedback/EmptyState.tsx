import React from 'react';

interface EmptyStateProps {
  title?: string;
  description: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  title = 'No records for selected filters',
  description,
}) => (
  <div className="rounded-xl border border-slate-200 bg-slate-50 p-6 text-center">
    <p className="text-sm font-semibold text-slate-700">{title}</p>
    <p className="text-xs text-slate-500 mt-1 max-w-md mx-auto">{description}</p>
  </div>
);
