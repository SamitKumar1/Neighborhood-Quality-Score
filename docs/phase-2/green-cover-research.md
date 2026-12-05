# Green Cover Source Research

**Status:** Verified for V1 (Sentinel-2 NDVI + OSM public parks separated; static WorldCover 2020–2021 used only for validation context).  
**Detailed evidence:** `backend/research/green_cover/docs/green_cover_feasibility_report.md` and `backend/research/green_cover/data/processed/green_cover_locality_summary.csv`

## Research questions

- **Which satellite, government, or mapped-feature datasets identify vegetation and public green spaces?**
  Copernicus Sentinel-2 L2A (`10 m` NDVI) measures total live vegetation cover; USGS Landsat 8/9 C2 L2 (`30 m`) offers a coarser pre-2017 backup; ESA WorldCover (`10 m`, `2020`/`2021`) classifies tree cover vs. grass/cropland/built-up; OpenStreetMap identifies mapped public parks (`leisure=park|garden`). NRSC Bhuvan (`HTTP 200` web viewer) lacked a verified automated raster API for V1.
- **Do they distinguish public parks from private lawns, tree canopy, agricultural land, and other vegetation?**
  No single dataset solves this alone. Sentinel-2 NDVI captures all vegetation indiscriminately (Pratap Vihar shows `30.90%` NDVI `> 0.20` despite only `0.32%` OSM parks and `3.67%` WorldCover tree cover because `21.84%` is grassland/cropland). Pairing Sentinel-2 NDVI with OSM `leisure=park|garden` keeps overall greenery separate from accessible parks.
- **What spatial resolution, season, cloud conditions, acquisition dates, and locality boundaries are usable?**
  Tile `T43RGM` (`EPSG:32643`, `10 m` Red/NIR, `20 m` `SCL` cloud mask) covers all 5 localities on a single pass (`0.0%` cloud on `2026-11-29` and `2025-04-08`). Because OSM lacks polygons for 4 of 5 localities (only Vasundhara has `way 513482517`), `1.5 km` circular buffers were tested around canonical points, with Mohan Nagar flagged **Low** confidence.
- **What historical imagery/feature snapshots and reuse terms are available?**
  Sentinel-2 L2A (`2017-03-21`–`2026-11-29`, `374` `<15%` cloud scenes) under Copernicus Sentinel open terms; Landsat C2 L2 (`2013-01-13`–`2026`, `429` scenes) under USGS Public Domain; ESA WorldCover (`2020`–`2021`) under CC-BY-4.0; OSM under ODbL (`© OpenStreetMap contributors`). Note `PB >= 4.00` Sentinel-2 scenes require `-1000` radiometric offset correction before NDVI calculation.

## Candidate source records

| Dataset / source | URL | Measure / spatial resolution | Locality coverage | Verified history / cadence | Licence / limitations | Finding |
|---|---|---|---|---|---|---|
| Copernicus Sentinel-2 L2A (Planetary Computer STAC & CDSE) | https://planetarycomputer.microsoft.com/api/stac/v1 | NDVI from `B08`/`B04` (`10 m`), `SCL` mask (`20 m`), tile `T43RGM` | All 5 localities covered simultaneously (`1.5 km` buffer; Mohan Nagar Low-confidence proxy) | `2017-03-21` to `2026-11-29` (`374` `<15%` cloud scenes; ~5-day revisit) | Copernicus open terms; seasonal variation (`Oct` vs `Nov`) & `PB >= 4.00` `-1000` offset; cannot separate public parks from private/crop vegetation | **Verified (Primary V1 vegetation cover)** |
| USGS Landsat C2 L2 (`LC08`/`LC09`) | https://planetarycomputer.microsoft.com/api/stac/v1 | Surface reflectance NDVI (`30 m`) | All 5 localities (`1.5 km` buffer) | `2013-01-13` to `2026` (`429` `<15%` cloud scenes) | USGS Public Domain; `30 m` pixels blur small urban parks; exclude `LE07` SLC-off | **Verified (Historical backup only)** |
| ESA WorldCover `10m` (`v100`/`v200`) | https://planetarycomputer.microsoft.com/api/stac/v1 | Discrete LULC classes (`10 m`) | All 5 localities (`N27E075` tile) | `2020` and `2021` snapshots only | CC-BY-4.0; static after `2021`, unsuitable for ongoing time-series | **Verified (Validation context only)** |
| OpenStreetMap Parks & Green Spaces | https://overpass-api.de/api/interpreter | Vector park/garden/green polygons (`EPSG:4326`) | All 5 buffers (`9`–`86` parks per `1.5 km` buffer) | Current snapshot (`2026-12-05`); continuous edits | ODbL (`© OpenStreetMap contributors`); mapping completeness varies; no maintenance quality | **Verified (Separate public-park metric)** |
| NRSC Bhuvan Thematic LULC | https://bhuvan-app1.nrsc.gov.in/thematic/thematic/index.php | Thematic LULC | Ghaziabad district viewer | Portal accessible (`HTTP 200`) | Government portal terms; no direct automated STAC/raster API verified | **Deferred** |

Define whether the intended measure is vegetation cover, publicly accessible green space, or access to parks; these are not interchangeable. For V1, **Satellite Vegetation Cover (NDVI > 0.20)** and **Mapped Public Parks (OSM `leisure=park|garden`)** are retained as separate indicators.