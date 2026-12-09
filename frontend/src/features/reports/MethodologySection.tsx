import React from 'react';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { ConfidenceTaxonomyCard } from '../../components/indicators/ConfidenceTaxonomyCard';

interface MethodologyTopic {
  title: string;
  badge: string;
  points: string[];
}

const TOPICS: MethodologyTopic[] = [
  {
    title: '1. Data Sources & Provenance',
    badge: 'Phase 2–3 Registry',
    points: [
      'Every imported observation traces via foreign key to source_datasets and data_sources with original_record_id preserved.',
      'Primary authoritative feeds: CPCB/UPPCB air monitoring, OpenStreetMap (ODbL), Copernicus/ESA Sentinel-2 L2A, NCRTC/DMRC/GDA/NHAI operational infrastructure, NCRB & UP Police SCRB crime reports, NHB RESIDEX, and RBI HPI.',
    ],
  },
  {
    title: '2. Indicator Definitions',
    badge: 'Domain Separation',
    points: [
      'AQI tracks strictly 5 approved 24H pollutants (PM2.5, PM10, NO2, SO2, NH3); daily CO/O3 means and unavailable Pb are excluded.',
      'Education counts 1/3/5 km school buffers while preserving colleges, kindergartens, and universities separately. Healthcare separates hospitals, clinics, pharmacies, doctors, centres, dentists, and labs.',
      'Sentinel-2 NDVI measures total spectral vegetation in a 1.5 km buffer; OSM green spaces separately count mapped parks and gardens.',
    ],
  },
  {
    title: '3. Geographic Methods & References',
    badge: 'WGS84 / EPSG:4326',
    points: [
      'validated_localities.json anchors the 5 canonical pilot localities: Vasundhara, Vaishali, Indirapuram, Pratap Vihar, and Mohan Nagar.',
      'Verified municipal boundary polygons remain unavailable in V1 (boundary_geometry = NULL); buffers must never be mislabeled as official ward boundaries.',
      'Mohan Nagar retains explicit low-confidence status using OSM station proxy node:6397652318.',
    ],
  },
  {
    title: '4. Distance Calculations',
    badge: 'PostGIS Geodesic',
    points: [
      'All proximity distances (station-to-locality, facility buffers at 1/3/5 km, green spaces at 1.5 km, operational transit) use PostGIS WGS84 geodesic straight-line calculations.',
      'Straight-line geodesic proximity does NOT measure road network distance, walking time, peak congestion, or interchange access.',
    ],
  },
  {
    title: '5. Data Limitations',
    badge: 'Disclosure Required',
    points: [
      'AQI readings originate from the nearest regional monitoring station, not in-locality sensors.',
      'OSM facility counts reflect community mapping completeness and omit capacity, bed counts, fees, or clinical accreditation.',
      'Water Availability and Power Reliability remain unavailable in V1 due to the absence of historical locality-level telemetry.',
    ],
  },
  {
    title: '6. Temporal Limitations',
    badge: 'Timestamp Integrity',
    points: [
      'Observation dates and data-collection timestamps remain separate database fields.',
      'Crime statistics cover 2010–2022 annual reports (2023–24 NCRB district and 2017–24 UP SCRB PDFs unavailable; IPC-to-BNS transition occurred July 2024).',
      'NHB RESIDEX HPI@Market currently stops at 2024-Q3 (trailing quarters preserved as missing gaps alongside HPI@Assessment through 2025-Q4).',
    ],
  },
  {
    title: '7. Missing-Data Treatment',
    badge: 'Zero-Imputation Ban',
    points: [
      'Missing values stay NULL/UNAVAILABLE and are never converted to 0 in ingestion, charts, tables, or comparisons.',
      'Unavailable indicators (Water, Power, 99acres asking prices) never penalize or reward a locality through hidden default values.',
    ],
  },
  {
    title: '8. Future Infrastructure Classification',
    badge: 'INFRA-08 / INFRA-09',
    points: [
      'Operational assets (INFRA-01..07) reside in transit_infrastructure; proposed developments (INFRA-08..09) live in infrastructure_projects and project_locality_impact.',
      'Proposed projects carry NULL distances and no verified corridor GIS geometry pending DPR sanction, and are strictly excluded from Current Quality Score and operational transit.',
    ],
  },
  {
    title: '9. Market Data Limitations',
    badge: 'Publication Gate',
    points: [
      'Raw and derived 99acres asking-price metrics remain blocked from public endpoints by PublicationPolicy (SOURCE_NOT_CLEARED) pending redistribution rights.',
      'NHB RESIDEX applies to Ghaziabad city (2017-18=100) and RBI HPI applies to Delhi city (2010-11=100). Neither represents locality transaction prices.',
    ],
  },
];

export const MethodologySection: React.FC = () => {
  const { data: spec } = useApiQuery(
    (signal) => apiClient.getScoringMethodology(signal),
    [],
  );

  return (
    <div className="space-y-6">
      <DisclosureBanner
        title="Frozen V0.1 Scoring Methodology & Evidence Transparency"
        tone="info"
        items={[
          spec
            ? `${spec.assessments.current_quality.display_label} • ${spec.weight_label} (${spec.methodology_version}, score_as_of_date ${spec.score_as_of_date}).`
            : 'V0.1 scoring methodology integrates audited evidence with literature-informed weights and scenario sensitivity ranges.',
          spec
            ? spec.assessments.current_quality.required_scope_disclosure
            : 'Water availability and power reliability are not included in the V1 score because validated locality-level data and methodology are not yet available.',
        ]}
      />

      {spec && (
        <Card
          title="Approved V0.1 Domain Weights & Normalization Summary"
          subtitle={`${spec.weight_label} • Minimum ${spec.missingness_and_coverage_policy.minimum_domain_coverage_count}/${spec.missingness_and_coverage_policy.total_v1_domains} domains (${spec.missingness_and_coverage_policy.minimum_domain_coverage_pct}%)`}
          action={<Badge tone="high">{spec.methodology_version}</Badge>}
        >
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 text-xs">
            {spec.hierarchy_and_weights.domains.map((dom) => (
              <div
                key={dom.domain_id}
                className="p-3 rounded-lg bg-slate-50 border border-slate-200 space-y-1"
              >
                <p className="font-semibold text-slate-900">{dom.name}</p>
                <p className="text-lg font-bold text-[#1e3a5f] tabular-nums">
                  {Math.round(dom.weight * 100)}%
                </p>
                <p className="text-[11px] text-slate-500">
                  {dom.indicators.map((i) => i.indicator_id).join(', ')}
                </p>
              </div>
            ))}
          </div>
        </Card>
      )}

      <ConfidenceTaxonomyCard />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {TOPICS.map((t) => (
          <Card
            key={t.title}
            title={t.title}
            action={<Badge tone="neutral">{t.badge}</Badge>}
          >
            <ul className="list-disc list-inside space-y-1.5 text-xs text-slate-700 leading-relaxed">
              {t.points.map((p, idx) => (
                <li key={idx}>{p}</li>
              ))}
            </ul>
          </Card>
        ))}
      </div>
    </div>
  );
};
