import React, { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { apiClient } from '../../services/api';
import { useApiQuery } from '../../hooks/useApiQuery';
import { useLocalities } from '../../hooks/useLocalities';
import { Card } from '../../components/cards/Card';
import { DisclosureBanner } from '../../components/cards/DisclosureBanner';
import { Button } from '../../components/common/Button';
import { LoadingState } from '../../components/feedback/LoadingState';
import { ErrorState } from '../../components/feedback/ErrorState';
import { InteractiveMap } from '../../components/map/InteractiveMap';
import { MapLayerControls } from '../../components/map/MapLayerControls';
import { MapLegend } from '../../components/map/MapLegend';
import { FeatureDetailsPanel } from '../../components/map/FeatureDetailsPanel';
import { AccessibilitySummaryPanel } from '../../components/map/AccessibilitySummaryPanel';
import { MAP_LAYERS, type MapLayerId, type SelectedMapFeature } from '../../components/map/mapLayers';
import { LocalitySearch } from './LocalitySearch';

const INITIAL_VISIBILITY = Object.fromEntries(
  MAP_LAYERS.map((l) => [l.id, l.defaultVisible]),
) as Record<MapLayerId, boolean>;

export const MapExplorerPage: React.FC = () => {
  const { localities, loading: locLoading, error: locError, refetch } = useLocalities();
  const [searchParams, setSearchParams] = useSearchParams();
  const [visibleLayers, setVisibleLayers] = useState<Record<MapLayerId, boolean>>(INITIAL_VISIBILITY);
  const [selectedFeature, setSelectedFeature] = useState<SelectedMapFeature | null>(null);

  const activeCode = searchParams.get('locality');
  const selected = useMemo(
    () => localities.find((l) => l.locality_code === activeCode) ?? localities[0] ?? null,
    [localities, activeCode],
  );
  const locId = selected?.locality_code || '';

  const { data: schoolsData, loading: eduLoading } = useApiQuery(
    (sig) => (locId ? apiClient.getLocalitySchools(locId, { radius_km: 5, limit: 200 }, sig) : Promise.resolve(null)),
    [locId],
  );
  const { data: hcData, loading: hcLoading } = useApiQuery(
    (sig) => (locId ? apiClient.getLocalityHealthcare(locId, { radius_km: 5, limit: 200 }, sig) : Promise.resolve(null)),
    [locId],
  );
  const { data: gcData } = useApiQuery(
    (sig) => (locId ? apiClient.getLocalityGreenCover(locId, { limit: 200 }, sig) : Promise.resolve(null)),
    [locId],
  );
  const { data: transitData } = useApiQuery(
    (sig) => (locId ? apiClient.getLocalityTransit(locId, undefined, sig) : Promise.resolve(null)),
    [locId],
  );
  const { data: aqiData } = useApiQuery(
    (sig) => (locId ? apiClient.getLocalityAqi(locId, { limit: 5 }, sig) : Promise.resolve(null)),
    [locId],
  );
  const { data: futureData } = useApiQuery(
    (sig) => (locId ? apiClient.getLocalityFutureInfrastructure(locId, sig) : Promise.resolve(null)),
    [locId],
  );

  if (locLoading) return <LoadingState message="Loading canonical localities for map…" />;
  if (locError || !selected) return <ErrorState message={locError || 'Localities unavailable'} onRetry={refetch} />;

  const hospitals = (hcData?.facilities ?? []).filter((f) => f.category === 'hospital');
  const clinics = (hcData?.facilities ?? []).filter((f) =>
    ['clinic', 'doctors', 'centre'].includes(f.category),
  );
  const transitAssets = transitData?.operational_assets ?? [];
  const aqiStations = aqiData?.station_associations ?? [];

  const layerCounts: Partial<Record<MapLayerId, number>> = {
    education: schoolsData?.facilities.length ?? 0,
    hospitals: hospitals.length,
    clinics: clinics.length,
    green_spaces: gcData?.osm_green_spaces.length ?? 0,
    ndvi: gcData?.satellite_vegetation.length ?? 0,
    metro: transitAssets.filter((t) => t.infra_type === 'metro_station').length,
    rrts: transitAssets.filter((t) => t.infra_type === 'rrts_station').length,
    roads: transitAssets.filter((t) => ['expressway', 'elevated_road', 'arterial_road'].includes(t.infra_type)).length,
    aqi_stations: aqiStations.length,
    future_infra: futureData?.projects.length ?? 0,
  };

  const toggleLayer = (id: MapLayerId) => {
    setVisibleLayers((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const selectLocality = (code: string) => {
    setSelectedFeature(null);
    setSearchParams({ locality: code });
  };

  return (
    <div className="space-y-6">
      <Card
        title="Interactive Geospatial Explorer (MapLibre GL JS)"
        subtitle="Explore canonical locality reference points, facilities, green spaces, AQI stations, and operational transit."
        action={
          <Link to={`/locality/${selected.locality_code}`}>
            <Button variant="primary" size="sm">
              Open {selected.name} Profile
            </Button>
          </Link>
        }
      >
        <div className="space-y-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div className="max-w-md w-full">
              <LocalitySearch
                placeholder="Search locality to focus map…"
                onSelect={(loc) => selectLocality(loc.locality_code)}
              />
            </div>
            <div className="flex flex-wrap gap-1.5">
              {localities.map((loc) => (
                <Button
                  key={loc.locality_code}
                  size="sm"
                  variant={loc.locality_code === selected.locality_code ? 'primary' : 'secondary'}
                  onClick={() => selectLocality(loc.locality_code)}
                >
                  {loc.name}
                </Button>
              ))}
            </div>
          </div>

          {selected.coordinate_confidence.toLowerCase() === 'low' && (
            <DisclosureBanner
              title="Low Geographic Confidence Proxy"
              items={[
                'Mohan Nagar uses an OSM station proxy point (node:6397652318); no authoritative polygon boundary exists.',
              ]}
              tone="warning"
            />
          )}

          {(eduLoading || hcLoading) && (
            <p className="text-[11px] text-slate-500">Syncing PostGIS geospatial layers for {selected.name}…</p>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            <div className="lg:col-span-3">
              <InteractiveMap
                localities={localities}
                selectedLocality={selected}
                education={schoolsData?.facilities ?? []}
                hospitals={hospitals}
                clinics={clinics}
                greenCover={gcData ?? null}
                transitAssets={transitAssets}
                aqiStations={aqiStations}
                futureInfra={futureData ?? null}
                visibleLayers={visibleLayers}
                onSelectLocality={(loc) => selectLocality(loc.locality_code)}
                onSelectFeature={setSelectedFeature}
              />
            </div>

            <div className="space-y-4">
              <FeatureDetailsPanel
                feature={selectedFeature}
                selectedLocalityName={selected.name}
                onClear={() => setSelectedFeature(null)}
              />
              <MapLayerControls
                visibleLayers={visibleLayers}
                counts={layerCounts}
                onToggle={toggleLayer}
              />
              <MapLegend />
            </div>
          </div>
        </div>
      </Card>

      <AccessibilitySummaryPanel
        localityName={selected.name}
        schools={schoolsData ?? null}
        healthcare={hcData ?? null}
        transit={transitData ?? null}
        aqi={aqiData ?? null}
        greenCover={gcData ?? null}
        futureInfra={futureData ?? null}
      />
    </div>
  );
};
