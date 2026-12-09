import React, { useEffect, useMemo, useRef, useState } from 'react';
import * as maplibregl from 'maplibre-gl';
import type * as GeoJSON from 'geojson';
import 'maplibre-gl/dist/maplibre-gl.css';
import { Card } from '../../components/cards/Card';
import { Badge } from '../../components/common/Badge';
import type { LocalityOverviewResponse } from '../../types/api';

interface ComparisonMapProps {
  localities: LocalityOverviewResponse[];
}

const OSM_STYLE: maplibregl.StyleSpecification = {
  version: 8,
  sources: {
    osm: {
      type: 'raster',
      tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
      tileSize: 256,
      attribution: '© OpenStreetMap contributors',
    },
  },
  layers: [{ id: 'osm-tiles', type: 'raster', source: 'osm' }],
};

export const ComparisonMap: React.FC<ComparisonMapProps> = ({ localities }) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const [mapReady, setMapReady] = useState(false);

  const featureCollection = useMemo<GeoJSON.FeatureCollection>(
    () => ({
      type: 'FeatureCollection',
      features: localities.map((ov) => ({
        type: 'Feature',
        geometry: {
          type: 'Point',
          coordinates: [ov.locality.longitude, ov.locality.latitude],
        },
        properties: {
          name: ov.locality.name,
          code: ov.locality.locality_code,
          confidence: ov.locality.coordinate_confidence,
        },
      })),
    }),
    [localities],
  );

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
      map.addSource('cmp-localities', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      });
      map.addLayer({
        id: 'cmp-localities-circle',
        type: 'circle',
        source: 'cmp-localities',
        paint: {
          'circle-radius': 9,
          'circle-color': [
            'case',
            ['==', ['get', 'confidence'], 'low'],
            '#e11d48',
            '#1e3a5f',
          ],
          'circle-stroke-width': 3,
          'circle-stroke-color': '#ffffff',
        },
      });
      map.addLayer({
        id: 'cmp-localities-label',
        type: 'symbol',
        source: 'cmp-localities',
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
      setMapReady(true);
    });

    mapRef.current = map;
    return () => {
      map.remove();
      mapRef.current = null;
      setMapReady(false);
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    (
      map.getSource('cmp-localities') as maplibregl.GeoJSONSource | undefined
    )?.setData(featureCollection);

    if (localities.length > 0) {
      const bounds = new maplibregl.LngLatBounds();
      for (const ov of localities) {
        bounds.extend([ov.locality.longitude, ov.locality.latitude]);
      }
      map.fitBounds(bounds, { padding: 60, maxZoom: 13.5, duration: 500 });
    }
  }, [featureCollection, localities, mapReady]);

  return (
    <Card
      title="Geographic Comparison Context (Canonical Reference Points)"
      subtitle="Verified boundary polygons remain unavailable in V1; reference points only (rose marker = low-confidence proxy)."
      action={<Badge tone="info">{localities.length} Plotted</Badge>}
    >
      <div className="space-y-3">
        <div className="relative w-full h-[360px] rounded-xl overflow-hidden border border-slate-200 bg-slate-100">
          <div ref={containerRef} className="w-full h-full" />
        </div>
        <div className="flex flex-wrap items-center gap-4 text-[11px] text-slate-600">
          <span className="inline-flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#1e3a5f] border border-white inline-block" />
            High-Confidence Canonical Reference Point
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-[#e11d48] border border-white inline-block" />
            Low-Confidence Station Proxy (Mohan Nagar — node:6397652318)
          </span>
        </div>
      </div>
    </Card>
  );
};
