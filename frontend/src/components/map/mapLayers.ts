export type MapLayerId =
  | 'education'
  | 'hospitals'
  | 'clinics'
  | 'green_spaces'
  | 'ndvi'
  | 'metro'
  | 'rrts'
  | 'roads'
  | 'aqi_stations'
  | 'future_infra';

export interface MapLayerMeta {
  id: MapLayerId;
  label: string;
  color: string;
  shape: 'circle' | 'polygon' | 'line' | 'dashed';
  defaultVisible: boolean;
}

export const MAP_LAYERS: MapLayerMeta[] = [
  { id: 'education', label: 'Education Facilities', color: '#4f46e5', shape: 'circle', defaultVisible: true },
  { id: 'hospitals', label: 'Hospitals', color: '#dc2626', shape: 'circle', defaultVisible: true },
  { id: 'clinics', label: 'Clinics (Separate)', color: '#0d9488', shape: 'circle', defaultVisible: true },
  { id: 'green_spaces', label: 'OSM Green Spaces', color: '#16a34a', shape: 'polygon', defaultVisible: false },
  { id: 'ndvi', label: 'Sentinel-2 NDVI Buffer (1.5 km)', color: '#15803d', shape: 'dashed', defaultVisible: false },
  { id: 'metro', label: 'Operational Metro Stations', color: '#2563eb', shape: 'circle', defaultVisible: true },
  { id: 'rrts', label: 'Operational RRTS Stations', color: '#7c3aed', shape: 'circle', defaultVisible: true },
  { id: 'roads', label: 'Operational Road Corridors', color: '#d97706', shape: 'line', defaultVisible: false },
  { id: 'aqi_stations', label: 'AQI Monitoring Stations', color: '#ea580c', shape: 'circle', defaultVisible: true },
  { id: 'future_infra', label: 'Future Infrastructure (Proposed)', color: '#64748b', shape: 'dashed', defaultVisible: false },
];

export interface SelectedMapFeature {
  layerId: MapLayerId;
  name: string;
  category: string;
  facilityType: string;
  coordinates?: [number, number];
  source: string;
  sourceId?: string;
  distanceKm?: number | null;
  confidence?: string;
  status?: string;
  associationMethod?: string;
  associatedLocality?: string;
  limitations: string[];
}
