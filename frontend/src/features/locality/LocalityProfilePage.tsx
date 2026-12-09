import React from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Button } from '../../components/common/Button';
import { Tabs, type TabItem } from '../../components/common/Tabs';
import { IndicatorHeader } from '../../components/indicators/IndicatorHeader';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { LocalityOverviewDashboard } from '../overview/LocalityOverviewDashboard';
import { AqiDashboard } from '../aqi';
import { EducationDashboard } from '../education';
import { HealthcareDashboard } from '../healthcare';
import { GreenCoverDashboard } from '../green-cover';
import { OperationalTransitDashboard } from '../transit';
import { LocalityFutureInfrastructureDashboard } from '../future-infrastructure';
import { CrimeContextDashboard } from '../crime';
import { WaterAvailabilityCard } from '../water';
import { PowerReliabilityCard } from '../power';
import { RealEstateDashboard } from '../real-estate';
import { ConfidenceTaxonomyCard } from '../../components/indicators/ConfidenceTaxonomyCard';
import { EvidenceDetailTrigger } from '../../components/indicators/EvidenceDetailTrigger';
import { ScoreExplainabilityPanel } from '../scoring';

const PROFILE_TABS: TabItem[] = [
  { id: 'overview', label: 'Overview' },
  { id: 'quality-score', label: 'Quality Score', badge: 'V0.1' },
  { id: 'aqi', label: 'AQI' },
  { id: 'schools', label: 'Schools' },
  { id: 'healthcare', label: 'Healthcare' },
  { id: 'green-cover', label: 'Green Cover' },
  { id: 'transit', label: 'Transit' },
  { id: 'future-infra', label: 'Future Infra', badge: 'Proposed' },
  { id: 'crime', label: 'Crime Context' },
  { id: 'property-prices', label: 'Real Estate', badge: 'Gated' },
  { id: 'water-power', label: 'Water & Power', badge: 'Unavailable' },
];

export const LocalityProfilePage: React.FC = () => {
  const { id = '' } = useParams<{ id: string }>();
  const [searchParams, setSearchParams] = useSearchParams();
  const activeTab = searchParams.get('tab') || 'overview';
  const { localities } = useLocalities();

  const { data, loading, error, refetch } = useApiQuery(
    (signal) => apiClient.getLocalityOverview(id, signal),
    [id],
  );

  if (loading) return <LoadingState message={`Loading overview for "${id}"…`} />;

  if (error || !data) {
    return (
      <div className="space-y-4">
        <ErrorState
          title={`Invalid or Unavailable Locality: "${id}"`}
          message={
            error ||
            'The requested locality identifier does not exist in the canonical V1 registry.'
          }
          onRetry={refetch}
        />
        {localities.length > 0 && (
          <Card title="Supported V1 Pilot Localities">
            <div className="flex flex-wrap gap-2">
              {localities.map((loc) => (
                <Link key={loc.locality_code} to={`/locality/${loc.locality_code}`}>
                  <Button variant="secondary" size="sm">
                    {loc.name}
                  </Button>
                </Link>
              ))}
            </div>
          </Card>
        )}
      </div>
    );
  }

  const loc = data.locality;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <IndicatorHeader
            title={`${loc.name} — Locality Overview`}
            confidence={loc.coordinate_confidence}
          />
          <p className="text-xs text-slate-500">
            {loc.city}, {loc.district}, {loc.state} • Canonical V1 Registry (No unapproved aggregate score)
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <EvidenceDetailTrigger
            buttonLabel="Confidence & Provenance"
            title={`${loc.name} — Evidence & Confidence Summary`}
            sourceOrganization="CPCB, OpenStreetMap, ESA Sentinel-2, NCRTC/DMRC, NCRB/UP SCRB, NHB, RBI"
            datasetName="Canonical Overview Aggregation"
            observationPeriod="Multiple V1 snapshots (2010–2026)"
            geographicResolution="Canonical point reference + domain-specific resolutions"
            measurementMethodology="Audited raw indicator retrieval without composite score aggregation"
            validationStatus="conditional"
            confidence={loc.coordinate_confidence}
            missingness="WATER, POWER: UNAVAILABLE • 99acres: SOURCE_NOT_CLEARED"
            coverage={`${Object.values(loc.data_availability).filter((v) => v === 'available').length}/${Object.keys(loc.data_availability).length} domains available`}
            disclosures={data.disclosures}
          />
          <Link to={`/report/${loc.locality_code}`}>
            <Button variant="secondary" size="sm">
              Consolidated Report (PDF)
            </Button>
          </Link>
          <Link to={`/map?locality=${loc.locality_code}`}>
            <Button variant="secondary" size="sm">
              Explore on Map
            </Button>
          </Link>
          <Link to={`/compare?ids=${loc.locality_code}`}>
            <Button variant="primary" size="sm">
              Compare Locality
            </Button>
          </Link>
        </div>
      </div>

      {loc.coordinate_confidence.toLowerCase() === 'low' && (
        <DisclosureBanner
          title="Low Geographic Confidence Proxy Warning"
          items={[
            'Mohan Nagar relies on OSM node:6397652318 (GT Road metro/railway station proxy).',
            'This reference point must not be interpreted as an authoritative locality centroid or municipal boundary.',
          ]}
          tone="warning"
        />
      )}

      <Tabs
        items={PROFILE_TABS}
        activeId={activeTab}
        onChange={(nextTab) => setSearchParams({ tab: nextTab })}
      />

      {activeTab === 'overview' && (
        <div className="space-y-6">
          <LocalityOverviewDashboard
            overview={data}
            onSelectTab={(tab) => setSearchParams({ tab })}
          />
          <ConfidenceTaxonomyCard />
        </div>
      )}

      {activeTab === 'quality-score' && (
        <ScoreExplainabilityPanel localityCode={loc.locality_code} />
      )}

      {activeTab === 'aqi' && <AqiDashboard localityCode={loc.locality_code} />}

      {activeTab === 'schools' && (
        <EducationDashboard localityCode={loc.locality_code} />
      )}

      {activeTab === 'healthcare' && (
        <HealthcareDashboard localityCode={loc.locality_code} />
      )}

      {activeTab === 'green-cover' && (
        <GreenCoverDashboard localityCode={loc.locality_code} />
      )}

      {activeTab === 'transit' && (
        <OperationalTransitDashboard localityCode={loc.locality_code} />
      )}

      {activeTab === 'future-infra' && (
        <LocalityFutureInfrastructureDashboard localityCode={loc.locality_code} />
      )}

      {activeTab === 'crime' && (
        <CrimeContextDashboard localityCode={loc.locality_code} />
      )}

      {activeTab === 'water-power' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <WaterAvailabilityCard localityName={loc.name} />
            <PowerReliabilityCard localityName={loc.name} />
          </div>
          <EvidencePanel
            title="Water & Power Availability Evidence Status"
            sourceOrganization="Ghaziabad Nagar Nigam / Jal Kal & PVVNL / UPERC (Pending)"
            datasetName="None verified for V1 pilot localities"
            observationPeriod="Unavailable"
            retrievalDate="Assessed during Phase 2 source audit"
            geographicResolution="locality (pending)"
            measurementMethodology="Deferred — requires verified municipal telemetry or historical feeder reliability records before activation."
            validationStatus="conditional"
            confidence="Unavailable"
            missingness="UNAVAILABLE"
            coverage="0 verified V1 observations; missingness preserved without zero-imputation."
            limitations={[
              'Water availability: municipal portals expose billing only without supply-hour/pressure logs.',
              'Power reliability: DISCOM shutdown notices lack historical archives and unplanned outage telemetry.',
            ]}
          />
        </div>
      )}

      {activeTab === 'property-prices' && (
        <RealEstateDashboard localityCode={loc.locality_code} />
      )}
    </div>
  );
};
