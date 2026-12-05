# Green Cover & Environmental Feasibility Report (Task 2.5)

**Status:** Feasible for V1 (with seasonal/buffer caveats)  
**Pilot Localities:** Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar  
**CRS Used:** `EPSG:32643` (UTM Zone 43N, matching Sentinel-2 tile `T43RGM`); GeoJSON outputs in `EPSG:4326`  
**Analysis Unit:** `1.5 km` circular buffer (`71,651` 10 m pixels per locality) around canonical coordinates from `backend/research/aqi/processed/validated_localities.json`

---

## 1. Sources Investigated

| Source | Status | Resolution | Verified History | Licence | Notes |
|---|---|---|---|---|---|
| Copernicus Sentinel-2 L2A (Planetary Computer STAC / CDSE) | **Verified** | `10 m` (`B04`, `B08`), `20 m` (`SCL`) | `2017-03-21` to `2026-11-29` (`374` `<15%` cloud items) | Copernicus Sentinel Data Terms (open, attribution) | Primary source for seasonal NDVI; requires `-1000` DN offset for `PB >= 4.00` |
| USGS Landsat C2 L2 (Planetary Computer STAC) | **Verified** | `30 m` | `2013-01-13` to `2026` (`429` `<15%` cloud items) | USGS Public Domain | Historical backup (`LC08`/`LC09` only; exclude `LE07` SLC-off); coarser for urban parks |
| ESA WorldCover 10 m (`v100` / `v200`) | **Verified** | `10 m` discrete classes | `2020`, `2021` (`2` tiles: `N27E075`) | CC-BY-4.0 | Distinguishes trees, grassland, cropland, and built-up; static (no post-2021 updates) |
| OpenStreetMap (`leisure=park\|garden`, `landuse`, `natural`) | **Verified** | Vector polygons (`EPSG:4326`) | Snapshot (`2026-12-05`) | ODbL (`© OpenStreetMap contributors`) | Identifies public parks; mapping completeness varies across localities |
| NRSC Bhuvan LULC Portal | **Deferred** | Thematic web GIS | Web portal (`HTTP 200`, `14.5 KB` HTML) | Government portal terms | No direct STAC/automated pixel API verified; superseded by Sentinel-2 + WorldCover |

---

## 2. Sample Results (`1.5 km` Buffer, `2026-11-29` Sentinel-2 L2A + `2021` WorldCover + OSM)

| Locality | Coord. Confidence | Mean NDVI | NDVI `> 0.20` (%) | NDVI `> 0.30` (%) | WorldCover Tree (%) | WorldCover Grass + Crop (%) | WorldCover Built-up (%) | OSM Parks (`count` / `% area`) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Vasundhara | High | `0.2357` | `49.02%` | `31.36%` | `11.24%` | `6.85%` | `77.84%` | `86` / `2.82%` |
| Vaishali | Medium | `0.2377` | `47.76%` | `31.25%` | `16.19%` | `4.17%` | `78.72%` | `39` / `3.56%` |
| Indirapuram | Medium | `0.2103` | `40.66%` | `25.30%` | `11.02%` | `6.93%` | `80.91%` | `42` / `6.07%` |
| Pratap Vihar | Medium | `0.1735` | `30.90%` | `19.42%` | `3.67%` | `21.84%` | `67.83%` | `9` / `0.32%` |
| Mohan Nagar | **Low** (proxy) | `0.2154` | `42.77%` | `27.86%` | `11.69%` | `11.55%` | `74.14%` | `70` / `2.23%` |

### Seasonal & Historical Sensitivity (`green_cover_ndvi_sample.csv`)
- **Latest Post-Monsoon (`2026-11-29`, `S2C`, `PB 5.13`):** `0.0%` masked cloud pixels; NDVI `> 0.20` ranges from `30.90%` (Pratap Vihar) to `49.02%` (Vasundhara).
- **Recent Summer (`2025-04-08`, `S2C`, `PB 5.11`):** `0.0%` masked cloud pixels; NDVI `> 0.20` ranges from `30.73%` (Pratap Vihar) to `51.16%` (Vaishali).
- **Historical Post-Monsoon (`2021-10-11`, `S2B`, `PB 3.0`):** `0.27%–1.33%` cloud-masked pixels; NDVI `> 0.20` is `44.88%–63.43%` due to earlier post-monsoon peak greenness (`Oct 11` vs `Nov 29`) and `PB 3.0` vs `PB 5.x` baseline difference.

---

## 3. Limitations & V1 Decisions
1. **Boundary limitation:** Only Vasundhara has an OSM residential polygon (`way 513482517`); standardized `1.5 km` buffers are required until official GDA/GNN ward polygons are acquired, and Mohan Nagar remains flagged **Low** confidence.
2. **Vegetation vs. public parks:** Keep **Total Vegetation Cover (Sentinel-2 NDVI > 0.20)** separate from **Public Park Space (OSM `leisure=park|garden`)** so agricultural/unmanaged grassland (e.g., Pratap Vihar's `21.84%` grass+crop) is not misrepresented as maintained parks.
3. **Seasonal locking:** V1 comparisons and future ML features must use fixed-season composites (e.g., Oct–Nov cloud-free median) rather than single dates from different months.