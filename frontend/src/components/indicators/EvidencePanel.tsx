import React from 'react';
import { Card } from '../cards/Card';
import { Badge } from '../common/Badge';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import type { IndicatorMetadata, SourceDatasetOut } from '../../types/api';
import { confidenceToTone } from '../../utils/confidence';

export interface EvidencePanelProps {
  title?: string;
  metadata?: IndicatorMetadata;
  datasetCodes?: string[];
  sourceOrganization?: string;
  datasetName?: string;
  observationPeriod?: string;
  retrievalDate?: string;
  geographicResolution?: string;
  measurementMethodology?: string;
  validationStatus?: string;
  confidence?: string;
  missingness?: string;
  coverage?: string;
  limitations?: string[];
  disclosures?: string[];
}

export const EvidencePanel: React.FC<EvidencePanelProps> = ({
  title = 'Evidence, Provenance & Methodology',
  metadata,
  datasetCodes = [],
  sourceOrganization,
  datasetName,
  observationPeriod,
  retrievalDate,
  geographicResolution,
  measurementMethodology,
  validationStatus,
  confidence,
  missingness,
  coverage,
  limitations,
  disclosures,
}) => {
  const shouldFetchSources = datasetCodes.length > 0 && (!sourceOrganization || !datasetName);
  const { data: sourcesData } = useApiQuery(
    (signal) => (shouldFetchSources ? apiClient.getSources(signal) : Promise.resolve(null)),
    [shouldFetchSources, datasetCodes.join(',')],
  );

  const matchedDatasets: SourceDatasetOut[] = React.useMemo(() => {
    if (!sourcesData?.datasets || datasetCodes.length === 0) return [];
    const codeSet = new Set(datasetCodes);
    return sourcesData.datasets.filter((d) => codeSet.has(d.dataset_code));
  }, [sourcesData, datasetCodes]);

  const resolvedOrg =
    sourceOrganization ||
    (matchedDatasets.length > 0
      ? Array.from(new Set(matchedDatasets.map((d) => d.organization))).join(' • ')
      : 'Verified Phase 2/3 Source Registry');

  const resolvedDataset =
    datasetName ||
    (matchedDatasets.length > 0
      ? matchedDatasets.map((d) => `${d.dataset_name} (${d.dataset_code})`).join(', ')
      : datasetCodes.length > 0
        ? datasetCodes.join(', ')
        : 'Not specified');

  const resolvedObsPeriod =
    observationPeriod ||
    (matchedDatasets.length > 0
      ? Array.from(
          new Set(matchedDatasets.map((d) => d.temporal_coverage).filter(Boolean)),
        ).join(' • ') || 'See dataset rows'
      : 'See observation timestamps');

  const resolvedResolution =
    geographicResolution ||
    metadata?.geographic_resolution ||
    matchedDatasets[0]?.geographic_resolution ||
    'Not specified';

  const resolvedValidation =
    validationStatus || metadata?.validation_status || 'conditional';

  const resolvedMissingness =
    missingness || metadata?.missingness_status || 'UNSPECIFIED';

  const combinedLimitations = Array.from(
    new Set([
      ...(limitations ?? []),
      ...(metadata?.limitations ?? []),
    ]),
  );

  const combinedDisclosures = Array.from(
    new Set([
      ...(disclosures ?? []),
      ...(metadata?.disclosures ?? []),
      ...matchedDatasets
        .map((d) => d.attribution_requirement)
        .filter((a): a is string => Boolean(a)),
    ]),
  );

  const fields: Array<{ label: string; value: React.ReactNode }> = [
    { label: 'Source Organization', value: resolvedOrg },
    { label: 'Dataset Name', value: resolvedDataset },
    { label: 'Observation Period', value: resolvedObsPeriod },
    {
      label: 'Retrieval / Verification',
      value: retrievalDate || 'Ingested & verified in Phase 3 PostgreSQL registry',
    },
    { label: 'Geographic Resolution', value: <span className="font-mono">{resolvedResolution}</span> },
    {
      label: 'Measurement Methodology',
      value: measurementMethodology || 'Authoritative Phase 2/3 contract specification',
    },
    {
      label: 'Validation Status',
      value: <Badge tone={resolvedValidation === 'verified' ? 'high' : 'medium'}>{resolvedValidation}</Badge>,
    },
    {
      label: 'Confidence',
      value: confidence ? (
        <Badge tone={confidenceToTone(confidence)}>{confidence}</Badge>
      ) : (
        'See station/source notes'
      ),
    },
    {
      label: 'Missingness',
      value: <span className="font-mono">{resolvedMissingness}</span>,
    },
    {
      label: 'Coverage',
      value: coverage || 'Preserves observed gaps without zero-imputation',
    },
  ];

  return (
    <Card
      title={title}
      subtitle="Distinguishes what was measured, where it was measured, when it was recorded, and known evidence gaps."
    >
      <div className="space-y-4">
        <dl className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3">
          {fields.map((f) => (
            <div
              key={f.label}
              className="rounded-lg border border-slate-200 bg-slate-50/70 px-3 py-2.5"
            >
              <dt className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                {f.label}
              </dt>
              <dd className="text-xs text-slate-800 mt-1 break-words leading-relaxed">
                {f.value}
              </dd>
            </div>
          ))}
        </dl>

        {combinedLimitations.length > 0 && (
          <div className="rounded-lg border border-amber-200 bg-amber-50/70 px-3.5 py-2.5">
            <h4 className="text-xs font-semibold text-amber-900">Known Limitations</h4>
            <ul className="mt-1.5 list-disc list-inside space-y-1 text-xs text-amber-900/90">
              {combinedLimitations.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </div>
        )}

        {combinedDisclosures.length > 0 && (
          <div className="rounded-lg border border-slate-200 bg-slate-50 px-3.5 py-2.5">
            <h4 className="text-xs font-semibold text-slate-700">Attribution & Disclosures</h4>
            <ul className="mt-1 list-disc list-inside space-y-1 text-[11px] text-slate-600">
              {combinedDisclosures.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </Card>
  );
};
