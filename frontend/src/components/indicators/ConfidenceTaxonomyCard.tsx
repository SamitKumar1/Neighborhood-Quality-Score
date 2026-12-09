import React from 'react';
import { Card } from '../cards/Card';
import { Badge, type BadgeTone } from '../common/Badge';

interface ConfidenceTaxonomyItem {
  label: string;
  backendSignal: string;
  tone: BadgeTone;
  explanation: string;
}

const CONFIDENCE_TAXONOMY: ConfidenceTaxonomyItem[] = [
  {
    label: 'Source Unavailable',
    backendSignal: 'UNAVAILABLE',
    tone: 'unavailable',
    explanation:
      'No verified historical locality dataset exists in V1 (Water Availability and Power Reliability). Never imputed as zero.',
  },
  {
    label: 'No Observations',
    backendSignal: 'NULL_UNAVAILABLE',
    tone: 'neutral',
    explanation:
      'Source exists, but specific days/quarters/stations lack readings (e.g., missing AQI sensor days or NHB HPI@Market trailing quarters).',
  },
  {
    label: 'Insufficient Monitoring',
    backendSignal: 'Poor coverage (>5 km gap)',
    tone: 'low',
    explanation:
      'Nearest CPCB monitoring station is over 5 km from the canonical locality reference point (e.g., Pratap Vihar).',
  },
  {
    label: 'Uncertain Geographic Reference',
    backendSignal: 'coordinate_confidence = low',
    tone: 'low',
    explanation:
      'Mohan Nagar uses an OSM station proxy (node:6397652318) rather than an authoritative residential centroid or polygon boundary.',
  },
  {
    label: 'Incomplete Coverage',
    backendSignal: 'validation_status = conditional',
    tone: 'medium',
    explanation:
      'Valid records with structural gaps: crowd-mapped OSM coverage limits, Sentinel-2 cloud cover, or 2023–24 NCRB/UP SCRB reporting gaps.',
  },
  {
    label: 'Restricted Publication',
    backendSignal: 'SOURCE_NOT_CLEARED',
    tone: 'unavailable',
    explanation:
      'Raw 99acres asking prices and derived metrics are withheld by PublicationPolicy until commercial redistribution rights are cleared.',
  },
  {
    label: 'Unverified Project Information',
    backendSignal: 'proposed / unknown confidence',
    tone: 'medium',
    explanation:
      'INFRA-08 and INFRA-09 await DPR approval and lack verified corridor GIS geometry; excluded from Current Quality Score.',
  },
];

export const ConfidenceTaxonomyCard: React.FC = () => (
  <Card
    title="Confidence & Data-Quality Taxonomy (Backend-Grounded)"
    subtitle="All labels map directly to backend metadata flags — no synthetic confidence percentages are invented."
  >
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 text-xs">
      {CONFIDENCE_TAXONOMY.map((item) => (
        <div
          key={item.label}
          className="rounded-lg border border-slate-200 bg-slate-50/70 p-3 space-y-1.5"
        >
          <div className="flex items-center justify-between gap-2">
            <span className="font-semibold text-slate-900">{item.label}</span>
            <Badge tone={item.tone}>{item.backendSignal}</Badge>
          </div>
          <p className="text-[11px] text-slate-600 leading-relaxed">{item.explanation}</p>
        </div>
      ))}
    </div>
  </Card>
);
