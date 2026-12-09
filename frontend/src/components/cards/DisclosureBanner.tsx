import React from 'react';

type DisclosureTone = 'info' | 'warning' | 'restricted';

const TONE_MAP: Record<DisclosureTone, string> = {
  info: 'bg-blue-50/70 border-blue-200 text-blue-950',
  warning: 'bg-amber-50 border-amber-300 text-amber-950',
  restricted: 'bg-slate-100 border-slate-300 text-slate-800',
};

interface DisclosureBannerProps {
  title: string;
  items: string[];
  tone?: DisclosureTone;
}

export const DisclosureBanner: React.FC<DisclosureBannerProps> = ({
  title,
  items,
  tone = 'warning',
}) => {
  if (!items.length) return null;
  return (
    <div className={`rounded-lg border px-4 py-3 text-xs ${TONE_MAP[tone]}`}>
      <p className="font-semibold mb-1">{title}</p>
      <ul className="list-disc list-inside space-y-0.5 opacity-90">
        {items.map((item, idx) => (
          <li key={idx}>{item}</li>
        ))}
      </ul>
    </div>
  );
};
