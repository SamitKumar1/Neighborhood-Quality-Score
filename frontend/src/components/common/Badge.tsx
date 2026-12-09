import React from 'react';

export type BadgeTone = 'neutral' | 'high' | 'medium' | 'low' | 'info' | 'unavailable';

const TONE_CLASSES: Record<BadgeTone, string> = {
  neutral: 'bg-slate-100 text-slate-700 border-slate-200',
  high: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  medium: 'bg-amber-50 text-amber-800 border-amber-200',
  low: 'bg-rose-50 text-rose-800 border-rose-200',
  info: 'bg-blue-50 text-blue-800 border-blue-200',
  unavailable: 'bg-slate-100 text-slate-600 border-slate-300 border-dashed',
};

interface BadgeProps {
  children: React.ReactNode;
  tone?: BadgeTone;
  title?: string;
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  tone = 'neutral',
  title,
  className = '',
}) => (
  <span
    title={title}
    className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium border ${TONE_CLASSES[tone]} ${className}`}
  >
    {children}
  </span>
);

