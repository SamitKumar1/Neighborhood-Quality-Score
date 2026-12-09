import React from 'react';

export interface TabItem {
  id: string;
  label: string;
  badge?: string;
}

interface TabsProps {
  items: TabItem[];
  activeId: string;
  onChange: (id: string) => void;
}

export const Tabs: React.FC<TabsProps> = ({ items, activeId, onChange }) => (
  <div className="border-b border-slate-200 flex flex-wrap gap-1" role="tablist">
    {items.map((tab) => {
      const active = tab.id === activeId;
      return (
        <button
          key={tab.id}
          role="tab"
          aria-selected={active}
          onClick={() => onChange(tab.id)}
          className={`px-3.5 py-2.5 text-xs font-semibold border-b-2 transition-colors cursor-pointer ${
            active
              ? 'border-[#1e3a5f] text-[#1e3a5f]'
              : 'border-transparent text-slate-500 hover:text-slate-800 hover:border-slate-300'
          }`}
        >
          <span>{tab.label}</span>
          {tab.badge && (
            <span className="ml-1.5 px-1.5 py-0.5 text-[10px] rounded bg-slate-100 text-slate-600">
              {tab.badge}
            </span>
          )}
        </button>
      );
    })}
  </div>
);
