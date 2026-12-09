import React, { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Button } from '../../components/common/Button';
import { FilterBar } from '../../components/common/FilterBar';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { EmptyState } from '../../components/feedback/EmptyState';
import { UnavailableState } from '../../components/feedback/UnavailableState';
import { MapPlaceholder } from '../../components/map/MapPlaceholder';
import { TimeSeriesChart } from '../../components/charts/TimeSeriesChart';
import { LocalitySearch } from '../locality/LocalitySearch';
import { LocalityCard } from '../locality/LocalityCard';

export const DashboardPage: React.FC = () => {
  const { localities, disclosures, loading, error, refetch } = useLocalities();
  const [selectedCode, setSelectedCode] = useState<string | null>(null);
  const [confidenceFilter, setConfidenceFilter] = useState<string>('all');

  const filteredLocalities = useMemo(() => {
    if (confidenceFilter === 'all') return localities;
    return localities.filter(
      (l) => l.coordinate_confidence.toLowerCase() === confidenceFilter,
    );
  }, [localities, confidenceFilter]);

  const selected = useMemo(() => {
    if (!localities.length) return null;
    if (selectedCode) {
      const match = localities.find((l) => l.locality_code === selectedCode);
      if (match) return match;
    }
    return localities[0];
  }, [localities, selectedCode]);

  const { data: aqiData, loading: aqiLoading } = useApiQuery(
    (signal) =>
      selected
        ? apiClient.getLocalityAqi(
            selected.locality_code,
            { pollutant: 'PM2.5', limit: 30 },
            signal,
          )
        : Promise.resolve(null),
    [selected?.locality_code],
  );

  if (loading) return <LoadingState message="Loading canonical V1 pilot localities…" />;
  if (error) {
    return (
      <ErrorState
        title="Backend API Unavailable"
        message={error}
        onRetry={refetch}
      />
    );
  }
  if (!localities.length) {
    return (
      <EmptyState
        title="No pilot localities returned"
        description="The backend locality registry returned 0 localities."
      />
    );
  }

  const pm25Points = (aqiData?.observations ?? [])
    .slice()
    .reverse()
    .map((o) => ({ x: o.observed_date, y: o.value }));

  return (
    <div className="space-y-6">
      <DisclosureBanner
        title="Platform Evidence & Scope Disclosures"
        items={disclosures}
        tone="info"
      />

      <Card
        title="Discover NCR Pilot Localities"
        subtitle={`Showing ${localities.length} canonical Ghaziabad localities from /api/v1/localities`}
      >
        <div className="space-y-4">
          <div className="max-w-xl">
            <LocalitySearch onSelect={(loc) => setSelectedCode(loc.locality_code)} />
          </div>

          <FilterBar>
            <span className="text-xs font-semibold text-slate-600">
              Coordinate Confidence:
            </span>
            {(['all', 'high', 'medium', 'low'] as const).map((tier) => (
              <Button
                key={tier}
                size="sm"
                variant={confidenceFilter === tier ? 'primary' : 'secondary'}
                onClick={() => setConfidenceFilter(tier)}
              >
                {tier === 'all' ? 'All Localities' : `${tier.toUpperCase()} Confidence`}
              </Button>
            ))}
          </FilterBar>

          {filteredLocalities.length === 0 ? (
            <EmptyState
              title="No localities match the selected confidence filter"
              description="Reset the confidence filter to view all five supported pilot localities."
            />
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {filteredLocalities.map((loc) => (
                <LocalityCard
                  key={loc.locality_code}
                  locality={loc}
                  selected={loc.locality_code === selected?.locality_code}
                  onSelect={(l) => setSelectedCode(l.locality_code)}
                />
              ))}
            </div>
          )}
        </div>
      </Card>

      {selected && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card
            className="lg:col-span-2"
            title={`Focused Preview — ${selected.name}`}
            subtitle="Interactive MapLibre GL JS layers will render here in Task 4.3"
            action={
              <Link to={`/map?locality=${selected.locality_code}`}>
                <Button variant="secondary" size="sm">
                  Open Map Explorer
                </Button>
              </Link>
            }
          >
            <MapPlaceholder
              localityName={selected.name}
              latitude={selected.latitude}
              longitude={selected.longitude}
              confidence={selected.coordinate_confidence}
            />
          </Card>

          <div className="space-y-4">
            <Card title="Recent PM2.5 Station Observations">
              {aqiLoading ? (
                <LoadingState message="Loading station PM2.5…" />
              ) : (
                <>
                  {aqiData?.nearest_station && (
                    <p className="text-[11px] text-slate-500 mb-2">
                      Station: {aqiData.nearest_station.official_name} (
                      {aqiData.nearest_station.distance_km} km •{' '}
                      {aqiData.nearest_station.coverage_status})
                    </p>
                  )}
                  <TimeSeriesChart
                    unit="µg/m³"
                    series={[
                      { name: 'PM2.5 (24H)', points: pm25Points, color: '#1e3a5f' },
                    ]}
                    showRangeSelector={false}
                    height={220}
                  />
                </>
              )}
            </Card>

            <UnavailableState
              indicatorName="Water & Power Reliability"
              reason="No locality-level historical supply-hour or unplanned-outage datasets exist for V1."
            />
          </div>
        </div>
      )}
    </div>
  );
};
