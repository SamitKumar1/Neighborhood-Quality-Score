import React, { useEffect, useMemo, useRef, useState } from 'react';
import * as maplibregl from 'maplibre-gl';
import type * as GeoJSON from 'geojson';
import 'maplibre-gl/dist/maplibre-gl.css';
import type {
  AqiStationAssociationOut,
  FacilityItemOut,
  FutureInfrastructureResponse,
  GreenCoverResponse,
  LocalitySummary,
  TransitItemOut,
} from '../../types/api';
import type { MapLayerId, SelectedMapFeature } from './mapLayers';

interface InteractiveMapProps {
  localities: LocalitySummary[];
  selectedLocality: LocalitySummary | null;
  education: FacilityItemOut[];
  hospitals: FacilityItemOut[];
  clinics: FacilityItemOut[];
  greenCover: GreenCoverResponse | null;
  transitAssets: TransitItemOut[];
  aqiStations: AqiStationAssociationOut[];
  futureInfra: FutureInfrastructureResponse | null;
  visibleLayers: Record<MapLayerId, boolean>;
  onSelectLocality: (locality: LocalitySummary) => void;
  onSelectFeature: (feature: SelectedMapFeature) => void;
}

const MAP_TILE_URL =
  import.meta.env.VITE_MAP_TILE_URL || 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
const MAP_TILE_ATTRIBUTION =
  import.meta.env.VITE_MAP_TILE_ATTRIBUTION || '© OpenStreetMap contributors (ODbL)';

const OSM_STYLE: maplibregl.StyleSpecification = {
  version: 8,
  sources: {
    osm: {
      type: 'raster',
      tiles: [MAP_TILE_URL],
      tileSize: 256,
      attribution: MAP_TILE_ATTRIBUTION,
    },
  },
  layers: [{ id: 'osm-tiles', type: 'raster', source: 'osm' }],
};

function makeCirclePolygon(lon: number, lat: number, radiusKm: number, steps = 64): GeoJSON.FeatureCollection {
  const coords: [number, number][] = [];
  const latRad = (lat * Math.PI) / 180;
  const dLat = radiusKm / 111.32;
  const dLon = radiusKm / (111.32 * Math.cos(latRad));
  for (let i = 0; i <= steps; i++) {
    const theta = (i / steps) * 2 * Math.PI;
    coords.push([lon + dLon * Math.cos(theta), lat + dLat * Math.sin(theta)]);
  }
  return {
    type: 'FeatureCollection',
    features: [
      {
        type: 'Feature',
        geometry: { type: 'Polygon', coordinates: [coords] },
        properties: { radius_km: radiusKm },
      },
    ],
  };
}

function emptyFC(): GeoJSON.FeatureCollection {
  return { type: 'FeatureCollection', features: [] };
}

function facilityToFC(items: FacilityItemOut[], layerId: MapLayerId): GeoJSON.FeatureCollection {
  return {
    type: 'FeatureCollection',
    features: items.map((f) => ({
      type: 'Feature',
      geometry: { type: 'Point', coordinates: [f.longitude, f.latitude] },
      properties: {
        layerId,
        name: f.name || f.facility_code,
        category: f.category,
        facilityType: f.category,
        source: f.source.name,
        sourceId: f.original_record_id,
        distanceKm: f.distance_km,
        validationStatus: f.validation_status,
        lon: f.longitude,
        lat: f.latitude,
      },
    })),
  };
}

export const InteractiveMap: React.FC<InteractiveMapProps> = ({
  localities,
  selectedLocality,
  education,
  hospitals,
  clinics,
  greenCover,
  transitAssets,
  aqiStations,
  futureInfra,
  visibleLayers,
  onSelectLocality,
  onSelectFeature,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [mapReady, setMapReady] = useState(false);

  const localitiesRef = useRef(localities);
  const onSelectLocalityRef = useRef(onSelectLocality);
  const onSelectFeatureRef = useRef(onSelectFeature);

  useEffect(() => {
    localitiesRef.current = localities;
    onSelectLocalityRef.current = onSelectLocality;
    onSelectFeatureRef.current = onSelectFeature;
  }, [localities, onSelectLocality, onSelectFeature]);

  const geoData = useMemo(() => {
    const locFC: GeoJSON.FeatureCollection = {
      type: 'FeatureCollection',
      features: localities.map((l) => ({
        type: 'Feature',
        geometry: { type: 'Point', coordinates: [l.longitude, l.latitude] },
        properties: {
          locality_code: l.locality_code,
          name: l.name,
          confidence: l.coordinate_confidence,
          isSelected: l.locality_code === selectedLocality?.locality_code,
        },
      })),
    };

    const eduFC = facilityToFC(education, 'education');
    const hospFC = facilityToFC(hospitals, 'hospitals');
    const clinicFC = facilityToFC(clinics, 'clinics');

    const gsFC: GeoJSON.FeatureCollection = {
      type: 'FeatureCollection',
      features: (greenCover?.osm_green_spaces ?? [])
        .filter((g) => g.geometry)
        .map((g) => ({
          type: 'Feature',
          geometry: g.geometry as unknown as GeoJSON.Geometry,
          properties: {
            layerId: 'green_spaces',
            name: g.name || g.space_code,
            category: 'OSM Green Space',
            facilityType: g.category,
            source: 'OpenStreetMap (ODbL)',
            sourceId: g.original_record_id,
            distanceKm: g.distance_km,
          },
        })),
    };

    const ndviFC = selectedLocality
      ? makeCirclePolygon(selectedLocality.longitude, selectedLocality.latitude, 1.5)
      : emptyFC();

    const toTransitFC = (items: TransitItemOut[], lid: MapLayerId): GeoJSON.FeatureCollection => ({
      type: 'FeatureCollection',
      features: items
        .filter((t) => t.geometry)
        .map((t) => ({
          type: 'Feature',
          geometry: t.geometry as unknown as GeoJSON.Geometry,
          properties: {
            layerId: lid,
            name: t.name,
            category: lid === 'roads' ? 'Operational Road Corridor' : 'Operational Transit',
            facilityType: t.infra_type,
            source: t.network || 'OpenStreetMap (ODbL)',
            sourceId: t.original_record_id,
            distanceKm: t.distance_km,
          },
        })),
    });

    const metroFC = toTransitFC(
      transitAssets.filter((t) => t.infra_type === 'metro_station'),
      'metro',
    );
    const rrtsFC = toTransitFC(
      transitAssets.filter((t) => t.infra_type === 'rrts_station'),
      'rrts',
    );
    const roadsFC = toTransitFC(
      transitAssets.filter((t) =>
        ['expressway', 'elevated_road', 'arterial_road'].includes(t.infra_type),
      ),
      'roads',
    );

    const aqiFC: GeoJSON.FeatureCollection = {
      type: 'FeatureCollection',
      features: aqiStations.map((s) => ({
        type: 'Feature',
        geometry: { type: 'Point', coordinates: [s.longitude, s.latitude] },
        properties: {
          layerId: 'aqi_stations',
          name: s.official_name,
          category: 'AQI Monitoring Station',
          facilityType: s.coverage_status,
          source: 'CPCB / UPPCB',
          sourceId: s.station_code,
          distanceKm: s.distance_km,
          lon: s.longitude,
          lat: s.latitude,
        },
      })),
    };

    const futureInfraFC: GeoJSON.FeatureCollection =
      selectedLocality && futureInfra?.projects.length
        ? {
            type: 'FeatureCollection',
            features: futureInfra.projects.map((p) => ({
              type: 'Feature',
              geometry: {
                type: 'Point',
                coordinates: [selectedLocality.longitude, selectedLocality.latitude],
              },
              properties: {
                layerId: 'future_infra',
                name: `${p.project_code}: ${p.name}`,
                category: 'Future Infrastructure (DPR Pending)',
                facilityType: p.infrastructure_type,
                status: p.status,
                associatedLocality: futureInfra.locality_name,
                associationMethod: `${p.distance_method} (${p.impact_type})`,
                source: p.impact_source_dataset_code
                  ? `${p.source_dataset_code} + ${p.impact_source_dataset_code}`
                  : p.source_dataset_code,
                sourceId: p.project_code,
                distanceKm: p.distance_km,
                validationStatus: p.impact_confidence,
                lon: selectedLocality.longitude,
                lat: selectedLocality.latitude,
              },
            })),
          }
        : emptyFC();

    const futureRingFC =
      selectedLocality && futureInfra?.projects.length
        ? makeCirclePolygon(selectedLocality.longitude, selectedLocality.latitude, 0.75)
        : emptyFC();

    return {
      locFC,
      eduFC,
      hospFC,
      clinicFC,
      gsFC,
      ndviFC,
      metroFC,
      rrtsFC,
      roadsFC,
      aqiFC,
      futureInfraFC,
      futureRingFC,
    };
  }, [localities, selectedLocality, education, hospitals, clinics, greenCover, transitAssets, aqiStations, futureInfra]);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = new maplibregl.Map({
      container: containerRef.current,
      style: OSM_STYLE,
      center: [77.375, 28.655],
      zoom: 12,
    });
    map.addControl(new maplibregl.NavigationControl(), 'top-right');
    map.addControl(new maplibregl.ScaleControl({ unit: 'metric' }), 'bottom-left');

    map.on('load', () => {
      // Sources
      map.addSource('localities-src', { type: 'geojson', data: emptyFC() });
      map.addSource('ndvi-src', { type: 'geojson', data: emptyFC() });
      map.addSource('green-spaces-src', { type: 'geojson', data: emptyFC() });
      map.addSource('roads-src', { type: 'geojson', data: emptyFC() });
      map.addSource('metro-src', { type: 'geojson', data: emptyFC() });
      map.addSource('rrts-src', { type: 'geojson', data: emptyFC() });
      map.addSource('aqi-src', { type: 'geojson', data: emptyFC() });
      map.addSource('future-infra-src', { type: 'geojson', data: emptyFC() });
      map.addSource('future-ring-src', { type: 'geojson', data: emptyFC() });

      const addClusterSource = (id: string) =>
        map.addSource(id, {
          type: 'geojson',
          data: emptyFC(),
          cluster: true,
          clusterMaxZoom: 14,
          clusterRadius: 40,
        });

      addClusterSource('education-src');
      addClusterSource('hospitals-src');
      addClusterSource('clinics-src');

      // NDVI 1.5km reference ring
      map.addLayer({
        id: 'ndvi-layer',
        type: 'line',
        source: 'ndvi-src',
        paint: { 'line-color': '#15803d', 'line-width': 2, 'line-dasharray': [4, 3] },
      });

      // Green spaces (polygons + points)
      map.addLayer({
        id: 'green_spaces-fill',
        type: 'fill',
        source: 'green-spaces-src',
        filter: ['==', '$type', 'Polygon'],
        paint: { 'fill-color': '#16a34a', 'fill-opacity': 0.3 },
      });
      map.addLayer({
        id: 'green_spaces-line',
        type: 'line',
        source: 'green-spaces-src',
        filter: ['==', '$type', 'Polygon'],
        paint: { 'line-color': '#15803d', 'line-width': 1.5 },
      });
      map.addLayer({
        id: 'green_spaces-pt',
        type: 'circle',
        source: 'green-spaces-src',
        filter: ['==', '$type', 'Point'],
        paint: { 'circle-radius': 5, 'circle-color': '#16a34a', 'circle-stroke-width': 1.5, 'circle-stroke-color': '#ffffff' },
      });

      // Road corridors
      map.addLayer({
        id: 'roads-layer',
        type: 'line',
        source: 'roads-src',
        paint: { 'line-color': '#d97706', 'line-width': 3, 'line-opacity': 0.85 },
      });

      // Clustered point layers helper
      const addClusterLayers = (prefix: string, src: string, color: string) => {
        map.addLayer({
          id: `${prefix}-clusters`,
          type: 'circle',
          source: src,
          filter: ['has', 'point_count'],
          paint: {
            'circle-color': color,
            'circle-radius': ['step', ['get', 'point_count'], 14, 15, 18, 50, 22],
            'circle-opacity': 0.85,
            'circle-stroke-width': 2,
            'circle-stroke-color': '#ffffff',
          },
        });
        map.addLayer({
          id: `${prefix}-cluster-count`,
          type: 'symbol',
          source: src,
          filter: ['has', 'point_count'],
          layout: { 'text-field': '{point_count_abbreviated}', 'text-size': 11 },
          paint: { 'text-color': '#ffffff' },
        });
        map.addLayer({
          id: `${prefix}-unclustered`,
          type: 'circle',
          source: src,
          filter: ['!', ['has', 'point_count']],
          paint: {
            'circle-color': color,
            'circle-radius': 6,
            'circle-stroke-width': 1.5,
            'circle-stroke-color': '#ffffff',
          },
        });

        map.on('click', `${prefix}-clusters`, async (e: maplibregl.MapLayerMouseEvent) => {
          const features = map.queryRenderedFeatures(e.point, { layers: [`${prefix}-clusters`] });
          const clusterId = features[0]?.properties?.cluster_id;
          const source = map.getSource(src) as maplibregl.GeoJSONSource | undefined;
          if (!source || clusterId === undefined) return;
          const zoom = await source.getClusterExpansionZoom(clusterId);
          const geom = features[0].geometry as GeoJSON.Point;
          map.easeTo({ center: geom.coordinates as [number, number], zoom });
        });
      };

      addClusterLayers('education', 'education-src', '#4f46e5');
      addClusterLayers('hospitals', 'hospitals-src', '#dc2626');
      addClusterLayers('clinics', 'clinics-src', '#0d9488');

      // Transit & AQI station points
      map.addLayer({
        id: 'metro-layer',
        type: 'circle',
        source: 'metro-src',
        paint: { 'circle-radius': 7, 'circle-color': '#2563eb', 'circle-stroke-width': 2, 'circle-stroke-color': '#ffffff' },
      });
      map.addLayer({
        id: 'rrts-layer',
        type: 'circle',
        source: 'rrts-src',
        paint: { 'circle-radius': 8, 'circle-color': '#7c3aed', 'circle-stroke-width': 2, 'circle-stroke-color': '#ffffff' },
      });
      map.addLayer({
        id: 'aqi_stations-layer',
        type: 'circle',
        source: 'aqi-src',
        paint: { 'circle-radius': 7, 'circle-color': '#ea580c', 'circle-stroke-width': 2, 'circle-stroke-color': '#ffffff' },
      });

      // Future infrastructure (visually differentiated hollow dashed halo — DPR/geometry pending)
      map.addLayer({
        id: 'future_infra-ring',
        type: 'line',
        source: 'future-ring-src',
        paint: { 'line-color': '#64748b', 'line-width': 2.5, 'line-dasharray': [2, 2] },
      });
      map.addLayer({
        id: 'future_infra-layer',
        type: 'circle',
        source: 'future-infra-src',
        paint: {
          'circle-radius': 15,
          'circle-color': 'rgba(100, 116, 139, 0.12)',
          'circle-stroke-width': 2.5,
          'circle-stroke-color': '#475569',
        },
      });

      // Canonical locality reference points (always visible)
      map.addLayer({
        id: 'localities-circle',
        type: 'circle',
        source: 'localities-src',
        paint: {
          'circle-radius': ['case', ['get', 'isSelected'], 10, 7],
          'circle-color': ['case', ['==', ['get', 'confidence'], 'low'], '#e11d48', '#1e3a5f'],
          'circle-stroke-width': 3,
          'circle-stroke-color': '#ffffff',
        },
      });
      map.addLayer({
        id: 'localities-label',
        type: 'symbol',
        source: 'localities-src',
        layout: {
          'text-field': ['get', 'name'],
          'text-offset': [0, 1.4],
          'text-size': 12,
          'text-anchor': 'top',
        },
        paint: {
          'text-color': '#0f172a',
          'text-halo-color': '#ffffff',
          'text-halo-width': 1.5,
        },
      });

      // Click handlers
      map.on('click', 'localities-circle', (e: maplibregl.MapLayerMouseEvent) => {
        const code = e.features?.[0]?.properties?.locality_code;
        const match = localitiesRef.current.find((l) => l.locality_code === code);
        if (match) onSelectLocalityRef.current(match);
      });

      const clickableLayers = [
        'education-unclustered',
        'hospitals-unclustered',
        'clinics-unclustered',
        'green_spaces-fill',
        'green_spaces-pt',
        'metro-layer',
        'rrts-layer',
        'roads-layer',
        'aqi_stations-layer',
        'future_infra-layer',
      ];
      for (const lid of clickableLayers) {
        map.on('mouseenter', lid, () => {
          map.getCanvas().style.cursor = 'pointer';
        });
        map.on('mouseleave', lid, () => {
          map.getCanvas().style.cursor = '';
        });
        map.on('click', lid, (e: maplibregl.MapLayerMouseEvent) => {
          const props = e.features?.[0]?.properties;
          if (!props) return;
          const coords =
            props.lon !== undefined && props.lat !== undefined
              ? ([Number(props.lon), Number(props.lat)] as [number, number])
              : undefined;
          const layerId = props.layerId as MapLayerId;
          const lims: string[] = [];
          if (layerId === 'aqi_stations') {
            lims.push('Station-level measurement, not an in-locality sensor.');
            if (Number(props.distanceKm) > 5) lims.push('Weak proximity (>5 km separation).');
          } else if (layerId === 'future_infra') {
            lims.push('No verified corridor GIS geometry; anchored to associated locality reference.');
            lims.push('Excluded from Current Quality Score & operational transit; association does not guarantee locality benefit.');
          } else {
            lims.push('Straight-line WGS84 geodesic distance (not road travel time).');
          }
          onSelectFeatureRef.current({
            layerId,
            name: String(props.name || 'Unnamed Feature'),
            category: String(props.category || layerId),
            facilityType: String(props.facilityType || ''),
            coordinates: coords,
            source: String(props.source || ''),
            sourceId: props.sourceId ? String(props.sourceId) : undefined,
            distanceKm:
              props.distanceKm !== undefined && props.distanceKm !== null
                ? Number(props.distanceKm)
                : null,
            confidence: props.validationStatus ? String(props.validationStatus) : undefined,
            status: props.status ? String(props.status) : undefined,
            associationMethod: props.associationMethod ? String(props.associationMethod) : undefined,
            associatedLocality: props.associatedLocality ? String(props.associatedLocality) : undefined,
            limitations: lims,
          });
        });
      }

      setMapReady(true);
    });

    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
      setMapReady(false);
    };
  }, []);

  // Update GeoJSON sources when data changes
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    (map.getSource('localities-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.locFC);
    (map.getSource('education-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.eduFC);
    (map.getSource('hospitals-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.hospFC);
    (map.getSource('clinics-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.clinicFC);
    (map.getSource('green-spaces-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.gsFC);
    (map.getSource('ndvi-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.ndviFC);
    (map.getSource('metro-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.metroFC);
    (map.getSource('rrts-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.rrtsFC);
    (map.getSource('roads-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.roadsFC);
    (map.getSource('aqi-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.aqiFC);
    (map.getSource('future-infra-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.futureInfraFC);
    (map.getSource('future-ring-src') as maplibregl.GeoJSONSource | undefined)?.setData(geoData.futureRingFC);
  }, [geoData, mapReady]);

  // Toggle layer visibility
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    const vis = (b: boolean) => (b ? 'visible' : 'none');

    const mapLayerPairs: [string, boolean][] = [
      ['education-clusters', visibleLayers.education],
      ['education-cluster-count', visibleLayers.education],
      ['education-unclustered', visibleLayers.education],
      ['hospitals-clusters', visibleLayers.hospitals],
      ['hospitals-cluster-count', visibleLayers.hospitals],
      ['hospitals-unclustered', visibleLayers.hospitals],
      ['clinics-clusters', visibleLayers.clinics],
      ['clinics-cluster-count', visibleLayers.clinics],
      ['clinics-unclustered', visibleLayers.clinics],
      ['green_spaces-fill', visibleLayers.green_spaces],
      ['green_spaces-line', visibleLayers.green_spaces],
      ['green_spaces-pt', visibleLayers.green_spaces],
      ['ndvi-layer', visibleLayers.ndvi],
      ['metro-layer', visibleLayers.metro],
      ['rrts-layer', visibleLayers.rrts],
      ['roads-layer', visibleLayers.roads],
      ['aqi_stations-layer', visibleLayers.aqi_stations],
      ['future_infra-ring', visibleLayers.future_infra],
      ['future_infra-layer', visibleLayers.future_infra],
    ];
    for (const [id, show] of mapLayerPairs) {
      if (map.getLayer(id)) {
        map.setLayoutProperty(id, 'visibility', vis(show));
      }
    }
  }, [visibleLayers, mapReady]);

  // Fly to selected canonical locality
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady || !selectedLocality) return;
    map.flyTo({
      center: [selectedLocality.longitude, selectedLocality.latitude],
      zoom: 13.2,
      duration: 700,
    });
  }, [selectedLocality, mapReady]);

  return (
    <div className="relative w-full h-[380px] sm:h-[460px] lg:h-[540px] rounded-xl overflow-hidden border border-slate-200 bg-slate-100">
      <div ref={containerRef} className="w-full h-full" />
      <div
        className="pointer-events-auto absolute bottom-2 right-2 z-10 rounded bg-white/90 px-2 py-0.5 text-[10px] text-slate-600 shadow-sm border border-slate-200"
        aria-label="Map attribution"
      >
        {MAP_TILE_ATTRIBUTION} • MapLibre GL • Copernicus Sentinel-2 • CPCB
      </div>

      {visibleLayers.ndvi && greenCover?.satellite_vegetation?.[0] && (
        <div className="absolute top-3 left-3 bg-white/95 backdrop-blur-xs border border-emerald-300 rounded-lg px-3 py-2 text-[11px] shadow-sm max-w-xs">
          <p className="font-semibold text-emerald-950">
            Sentinel-2 1.5 km Analysis Buffer (Not a Ward Boundary)
          </p>
          <p className="text-emerald-900">
            Mean NDVI: <b>{greenCover.satellite_vegetation[0].mean_ndvi ?? '—'}</b> • Veg &gt; 0.20:{' '}
            <b>{greenCover.satellite_vegetation[0].veg_pct_gt_0_20 ?? '—'}%</b> (
            {greenCover.satellite_vegetation[0].acquisition_date})
          </p>
        </div>
      )}

      {visibleLayers.future_infra && futureInfra && (
        <div className="absolute bottom-3 right-3 bg-white/95 backdrop-blur-xs border-2 border-dashed border-slate-500 rounded-lg px-3 py-2.5 text-[11px] shadow-md max-w-sm">
          <p className="font-bold text-slate-900 mb-1">
            Proposed Future Infrastructure (DPR Pending — No Verified Geometry)
          </p>
          <ul className="space-y-1 text-slate-700">
            {futureInfra.projects.map((p) => (
              <li key={p.project_code}>
                <button
                  type="button"
                  onClick={() =>
                    onSelectFeature({
                      layerId: 'future_infra',
                      name: `${p.project_code}: ${p.name}`,
                      category: 'Future Infrastructure (DPR Pending)',
                      facilityType: p.infrastructure_type,
                      status: p.status,
                      associatedLocality: futureInfra.locality_name,
                      associationMethod: `${p.distance_method} (${p.impact_type})`,
                      coordinates: selectedLocality
                        ? [selectedLocality.longitude, selectedLocality.latitude]
                        : undefined,
                      source: p.impact_source_dataset_code
                        ? `${p.source_dataset_code} + ${p.impact_source_dataset_code}`
                        : p.source_dataset_code,
                      sourceId: p.project_code,
                      distanceKm: p.distance_km ?? null,
                      confidence: p.impact_confidence,
                      limitations: [
                        p.impact_description || 'Proposed corridor — alignment/DPR pending sanction.',
                        'No verified corridor GIS geometry; excluded from operational transit & Current Quality Score.',
                      ],
                    })
                  }
                  className="text-left hover:underline text-[#1e3a5f] cursor-pointer"
                >
                  <span className="font-mono font-semibold">{p.project_code}</span> ({p.status}): {p.name}
                </button>
              </li>
            ))}
          </ul>
          <p className="text-[10px] text-slate-500 mt-1.5">
            Click a project or dashed halo to inspect locality association, confidence &amp; source.
          </p>
        </div>
      )}
    </div>
  );
};
