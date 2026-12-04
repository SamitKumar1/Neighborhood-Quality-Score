# V1 Decisions — Schools & Healthcare Accessibility (Task 2.4)

The following 12 technical and methodological decisions govern V1 indicator integration for Schools and Healthcare Accessibility:

1. **Primary geocoded source:** OpenStreetMap (Overpass API) is the primary source for individual geocoded education (`186` facilities) and healthcare (`274` facilities) discovery.
2. **Separate official school inventory:** Samagra Shiksha UP (`752` non-geocoded records; `526` unique non-null 11-digit UDISE codes) is retained strictly as a separate official district-level school inventory.
3. **No unverified cross-source merging:** The `186` OSM education facilities and `752` Samagra Shiksha UP records must **not** be treated as matched or deduplicated unless individual matches are manually/coordinate-verified (`0` verified matches in V1).
4. **Separate healthcare categories:** `hospital` (`134`), `clinic` (`66`), `doctors` (`20`), `pharmacy` (`32`), `centre` (`9`), `dentist` (`8`), and `diagnostic_laboratory` (`5`) remain distinct categories (with `clinic + doctors + centre` explicitly documented when grouped in preliminary clinic proximity).
5. **Distance methodology:** Accessibility uses straight-line **WGS84 (`EPSG:4326`) ellipsoidal geodesic distances** from representative locality reference points.
6. **Proximity bands:** V1 proximity bands are `<= 1 km`, `<= 3 km`, and `<= 5 km` (inclusive).
7. **Spatial interpretation:** Straight-line geodesic proximity is **not** equivalent to road-network travel time, walking/driving distance, or official municipal locality-boundary coverage.
8. **Missing attributes remain unknown:** Missing ownership (`operator:type`), education levels (`grades`/`isced:level`), bed capacity (`beds`/`healthcare:capacity`), and facility quality remain `null`/unknown.
9. **No attribute inference:** Government vs. private ownership and facility capacity will **never** be inferred from facility names.
10. **OSM licensing & attribution:** All OSM-derived datasets retain `© OpenStreetMap contributors` attribution, `https://www.openstreetmap.org/copyright`, and ODbL licensing documentation.
11. **Accessibility vs. quality:** Facility counts and proximity are preliminary accessibility indicators only, **not** standalone measures of school or healthcare quality.
12. **Mohan Nagar proxy flag:** Mohan Nagar's current reference point (`28.6785372, 77.3840026`, `node:6397652318` metro station proxy) must remain explicitly flagged as **LOW confidence** until a verified locality centroid or official boundary is obtained.
