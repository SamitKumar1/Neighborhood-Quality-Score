import React from 'react';

interface LoadingStateProps {
  message?: string;
}

export const LoadingState: React.FC<LoadingStateProps> = ({
  message = 'Loading verified neighbourhood data…',
}) => (
  <div className="rounded-xl border border-slate-200 bg-white p-6 space-y-3 animate-pulse">
    <div className="h-4 w-44 bg-slate-200 rounded" />
    <div className="h-3 w-full bg-slate-100 rounded" />
    <div className="h-3 w-5/6 bg-slate-100 rounded" />
    <p className="text-xs text-slate-400 pt-1">{message}</p>
  </div>
);
