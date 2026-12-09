import React from 'react';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';

const DISTINCTIONS = [
  {
    term: 'Asking Price != Transaction Price',
    detail:
      'Portal asking prices (e.g., 99acres listings) reflect seller expectations prior to negotiation, whereas NHB Assessment / RBI registered figures reflect valuation or registration benchmarks.',
  },
  {
    term: 'HPI != Direct Property Price (INR/sq ft)',
    detail:
      'House Price Indices are dimensionless relative indices normalized to a base fiscal year (2017-18=100 for NHB; 2010-11=100 for RBI) and cannot be read as per-sq-ft rupees.',
  },
  {
    term: 'City-Level != Locality-Level Data',
    detail:
      'NHB RESIDEX applies to Ghaziabad city overall and RBI HPI applies to Delhi overall — neither measures micro-market pricing inside Indirapuram, Vaishali, Vasundhara, Pratap Vihar, or Mohan Nagar.',
  },
  {
    term: 'Historical Index != Future Appreciation',
    detail:
      'Past quarterly index movement does not guarantee future capital appreciation. Predictive appreciation modeling (XGBoost + SHAP) belongs to Phase 6 and is excluded here.',
  },
];

export const MarketTerminologyCard: React.FC = () => (
  <Card
    title="Market Terminology & Analytical Distinctions"
    subtitle="Required domain safeguards separating asking prices, registered indices, city scope, and future outlook."
    action={<Badge tone="info">Reference Guide</Badge>}
  >
    <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5 text-xs">
      {DISTINCTIONS.map((d) => (
        <div
          key={d.term}
          className="rounded-lg border border-slate-200 bg-slate-50/70 p-3.5 space-y-1"
        >
          <p className="font-semibold text-slate-900">{d.term}</p>
          <p className="text-slate-600 leading-relaxed">{d.detail}</p>
        </div>
      ))}
    </div>
  </Card>
);
