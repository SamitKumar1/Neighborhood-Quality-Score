import React, { useMemo } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Badge } from '../../components/common/Badge';
import { Button } from '../../components/common/Button';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import { ComparisonBarChart } from '../../components/charts/ComparisonBarChart';
import { EvidencePanel } from '../../components/indicators/EvidencePanel';
import { confidenceToTone } from '../../utils/confidence';
import { ComparisonSelector } from './ComparisonSelector';
import { ComparabilitySafeguardsCard } from './ComparabilitySafeguardsCard';
import { ComparisonMatrixTable } from './ComparisonMatrixTable';
import { ComparisonMap } from './ComparisonMap';

export const ComparisonPage: React.FC = () => {
  const { localities, loading: locLoading, error: locError, refetch: refetchLocs } =
    useLocalities();
  const [searchParams, setSearchParams] = useSearchParams();

  const selectedIds = useMemo(() => {
    const validSet = new Set(localities.map((l) => l.locality_code));
    const raw = searchParams.get('ids');
    if (raw) {
      const parsed = Array.from(
        new Set(
          raw
            .split(',')
            .map((s) => s.trim().toLowerCase())
            .filter((code) => !validSet.size || validSet.has(code)),
        ),
      );
      return parsed.slice(0, 5);
    }
    return localities.slice(0, 5).map((l) => l.locality_code);
  }, [searchParams, localities]);

  const canCompare = selectedIds.length >= 2 && selectedIds.length <= 5;

  const { data, loading, error, refetch } = useApiQuery(
    (signal) =>
      canCompare
        ? apiClient.compareLocalities(selectedIds, signal)
        : Promise.resolve(null),
    [canCompare, selectedIds.join(',')],
  );

  const handleChangeSelection = (nextIds: string[]) => {
    setSearchParams(nextIds.length ? { ids: nextIds.join(',') } : {});
  };

  if (locLoading) return <LoadingState message="Loading canonical localities…" />;
  if (locError) return <ErrorState message={locError} onRetry={refetchLocs} />;

  const compared = data?.localities ?? [];
  const names = compared.map((l) => l.locality.name);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-slate-900">
            Evidence-Based Locality Comparison
          </h1>
          <p className="text-xs text-slate-500">
            Compare 2 to 5 canonical NCR pilot localities side-by-side without arbitrary composite scores or rankings.
          </p>
        </div>
        <Badge tone="unavailable">No Automatic Winner / Composite Score</Badge>
      </div>

      <DisclosureBanner
        title="Comparison Integrity &amp; Coverage Parity Policy"
        tone="info"
        items={[
          'No overall winner or unapproved composite Quality Score is calculated — inspect differences across each domain directly.',
          'Missing values remain missing (never converted to zero) and unequal evidence coverage or proxy confidence (e.g., Mohan Nagar low-confidence proxy or Pratap Vihar 5.055 km AQI station) is never treated as equivalent.',
        ]}
      />

      <ComparisonSelector
        allLocalities={localities}
        selectedIds={selectedIds}
        onChangeSelection={handleChangeSelection}
      />

      {!canCompare && (
        <Card>
          <EmptyState
            title="Select between 2 and 5 localities to compare"
            description="Choose at least two canonical localities above to load side-by-side cards, comparison charts, matrix evidence, and geographic context."
          />
        </Card>
      )}

      {canCompare && loading && (
        <LoadingState message={`Comparing ${selectedIds.length} localities…`} />
      )}

      {canCompare && !loading && error && (
        <ErrorState message={error} onRetry={refetch} />
      )}

      {canCompare && !loading && data && compared.length > 0 && (
        <>
          <ComparabilitySafeguardsCard localities={compared} />

          {/* Side-by-Side Locality Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {compared.map((ov) => {
              const loc = ov.locality;
              const availEntries = Object.entries(loc.data_availability);
              const availableCount = availEntries.filter(([, v]) => v === 'available').length;
              return (
                <Card
                  key={loc.locality_code}
                  title={loc.name}
                  subtitle={`${loc.city}, ${loc.district}`}
                  action={
                    <Badge tone={confidenceToTone(loc.coordinate_confidence)}>
                      {loc.coordinate_confidence.toUpperCase()} Conf.
                    </Badge>
                  }
                >
                  <div className="space-y-3 text-xs text-slate-700">
                    <dl className="space-y-1">
                      <div className="flex justify-between gap-2">
                        <dt className="text-slate-500">Reference Point</dt>
                        <dd className="font-mono text-[11px]">
                          {loc.latitude.toFixed(4)}, {loc.longitude.toFixed(4)}
                        </dd>
                      </div>
                      <div className="flex justify-between gap-2">
                        <dt className="text-slate-500">Boundary Geometry</dt>
                        <dd>{loc.boundary_availability_status}</dd>
                      </div>
                      <div className="flex justify-between gap-2">
                        <dt className="text-slate-500">AQI Nearest Station</dt>
                        <dd>
                          {ov.aqi_context.nearest_station
                            ? `${ov.aqi_context.nearest_station.distance_km} km (${ov.aqi_context.nearest_station.coverage_status})`
                            : 'Unavailable'}
                        </dd>
                      </div>
                      <div className="flex justify-between gap-2">
                        <dt className="text-slate-500">Nearest Metro / RRTS</dt>
                        <dd>
                          {ov.operational_transit.nearest_metro_station
                            ? `${ov.operational_transit.nearest_metro_station.distance_km} km`
                            : '—'}{' '}
                          /{' '}
                          {ov.operational_transit.nearest_rrts_station
                            ? `${ov.operational_transit.nearest_rrts_station.distance_km} km`
                            : '—'}
                        </dd>
                      </div>
                    </dl>

                    <div className="pt-2 border-t border-slate-100 space-y-1.5">
                      <p className="text-[11px] font-semibold text-slate-500">
                        Domain Availability ({availableCount}/{availEntries.length} V1 Domains)
                      </p>
                      <div className="flex flex-wrap gap-1">
                        {availEntries.map(([domain, status]) => (
                          <Badge
                            key={domain}
                            tone={status === 'available' ? 'high' : 'unavailable'}
                          >
                            {domain}: {status}
                          </Badge>
                        ))}
                      </div>
                    </div>

                    {loc.limitations && (
                      <p className="text-[11px] text-amber-800 bg-amber-50 border border-amber-200 rounded p-2">
                        {loc.limitations}
                      </p>
                    )}

                    <div className="flex gap-2 pt-1">
                      <Link to={`/locality/${loc.locality_code}`}>
                        <Button size="sm" variant="primary">
                          View Profile
                        </Button>
                      </Link>
                      <Link to={`/map?locality=${loc.locality_code}`}>
                        <Button size="sm" variant="secondary">
                          Map
                        </Button>
                      </Link>
                    </div>
                  </div>
                </Card>
              );
            })}
          </div>

          {/* Comprehensive Side-by-Side Matrix */}
          <ComparisonMatrixTable localities={compared} />

          {/* Plotly Comparison Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <Card
              title="Education & Healthcare Facility Counts (<= 5 km)"
              subtitle="Schools, Hospitals, and Clinics kept as distinct categories (geodesic 5 km buffer)."
            >
              <ComparisonBarChart
                unit="facilities"
                series={[
                  {
                    name: 'Schools <= 5 km',
                    categories: names,
                    values: compared.map(
                      (l) => l.education_accessibility.school_within_5km ?? null,
                    ),
                    color: '#4f46e5',
                  },
                  {
                    name: 'Hospitals <= 5 km (Separate)',
                    categories: names,
                    values: compared.map(
                      (l) => l.healthcare_accessibility.category_summary?.hospital?.within_5km ?? null,
                    ),
                    color: '#dc2626',
                  },
                  {
                    name: 'Clinics <= 5 km (Separate)',
                    categories: names,
                    values: compared.map(
                      (l) => l.healthcare_accessibility.category_summary?.clinic?.within_5km ?? null,
                    ),
                    color: '#0d9488',
                  },
                ]}
              />
            </Card>

            <Card
              title="Operational Transit Proximity (Geodesic km)"
              subtitle="Shorter bars indicate closer straight-line proximity; proposed INFRA-08/09 excluded."
            >
              <ComparisonBarChart
                unit="km"
                series={[
                  {
                    name: 'Nearest Metro (km)',
                    categories: names,
                    values: compared.map(
                      (l) => l.operational_transit.nearest_metro_station?.distance_km ?? null,
                    ),
                    color: '#2563eb',
                  },
                  {
                    name: 'Nearest RRTS (km)',
                    categories: names,
                    values: compared.map(
                      (l) => l.operational_transit.nearest_rrts_station?.distance_km ?? null,
                    ),
                    color: '#7c3aed',
                  },
                  {
                    name: 'Nearest Expressway (km)',
                    categories: names,
                    values: compared.map(
                      (l) => l.operational_transit.nearest_expressway_km ?? null,
                    ),
                    color: '#d97706',
                  },
                ]}
              />
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <Card
              title="Satellite Vegetation Coverage (Sentinel-2 NDVI > 0.20)"
              subtitle="Percentage of 10 m pixels > 0.20 NDVI within 1.5 km buffer (NOT public park area)."
            >
              <ComparisonBarChart
                unit="% vegetated"
                series={[
                  {
                    name: 'Vegetated Area % (NDVI > 0.20)',
                    categories: names,
                    values: compared.map(
                      (l) => l.green_cover.satellite_vegetation_latest?.veg_pct_gt_0_20 ?? null,
                    ),
                    color: '#15803d',
                  },
                  {
                    name: 'Dense Vegetation % (NDVI > 0.30)',
                    categories: names,
                    values: compared.map(
                      (l) =>
                        l.green_cover.satellite_vegetation_latest?.dense_veg_pct_gt_0_30 ?? null,
                    ),
                    color: '#065f46',
                  },
                ]}
              />
            </Card>

            <Card
              title="OSM Green Spaces (Within 1.5 km)"
              subtitle="Crowd-mapped parks & gardens (separate from Sentinel-2 NDVI total vegetation)."
            >
              <ComparisonBarChart
                unit="features"
                series={[
                  {
                    name: 'OSM Green Spaces (1.5 km)',
                    categories: names,
                    values: compared.map(
                      (l) => l.green_cover.osm_green_spaces_within_1_5km_count ?? null,
                    ),
                    color: '#16a34a',
                  },
                ]}
              />
            </Card>
          </div>

          <Card
            title="Nearest AQI Monitoring Station Distance (km)"
            subtitle="Station proximity only (closer station = stronger proxy representativeness; >5 km indicates weak coverage)."
          >
            <ComparisonBarChart
              unit="km"
              series={[
                {
                  name: 'Nearest CPCB Station Distance (km)',
                  categories: names,
                  values: compared.map(
                    (l) => l.aqi_context.nearest_station?.distance_km ?? null,
                  ),
                  color: '#ea580c',
                },
              ]}
              height={260}
            />
          </Card>

          {/* Geographic Map Context */}
          <ComparisonMap localities={compared} />

          {/* Evidence & Sources */}
          <EvidencePanel
            title="Comparison Evidence, Provenance & Methodology"
            sourceOrganization="CPCB / UPPCB, OpenStreetMap, ESA Sentinel-2, NCRTC/DMRC, NCRB/UP SCRB, NHB, RBI"
            datasetName="Canonical multi-domain comparison via GET /api/v1/localities/compare"
            observationPeriod="Mixed V1 periods (see individual indicator tabs for exact timestamps)"
            geographicResolution="Mixed: point buffers, monitoring_station, district/city macro"
            measurementMethodology="Side-by-side raw evidence comparison; missing indicators preserved as NULL/UNAVAILABLE without zero-imputation or arbitrary composite weighting."
            validationStatus="conditional"
            confidence="Locality-specific (Mohan Nagar uses low-confidence proxy)"
            missingness="WATER & POWER: UNAVAILABLE; 99acres: SOURCE_NOT_CLEARED"
            coverage={`${compared.length} localities compared`}
            disclosures={data.disclosures}
          />
        </>
      )}
    </div>
  );
};
