# AQI Data Source Research

**Project:** Neighbourhood Quality Score for NCR Homebuyers  
**Indicator:** Air Quality Index (AQI) / Air Pollution  
**Research status:** Source investigation and geographic coverage analysis completed; historical station-level investigation pending  
**Last updated:** 2 December 2026  
**Responsible developer:** Developer 1 (Source Investigation), Developer 2 (Geographic Coverage Analysis)

---

## 1. Research Objective

The objective of this investigation is to identify reliable air-quality data sources for the five pilot localities:

1. Vasundhara
2. Vaishali
3. Indirapuram
4. Pratap Vihar
5. Mohan Nagar

The investigation focuses on:

- Availability of current air-quality observations.
- Availability of historical AQI data.
- Geographic resolution of each source.
- Availability of monitoring-station coordinates.
- Data formats and API accessibility.
- Missing values and duplicate records.
- Suitability for current neighbourhood assessment and historical ML research.

**Important:** The project's V1 scoring unit is the entire locality. However, the geographic resolution of the original source must be preserved. A monitoring-station reading must not automatically be treated as a direct measurement of an entire locality.

---

## 2. Source 1: data.gov.in — Real-time Air Quality Data

### 2.1 Source Information

| Attribute | Details |
|---|---|
| Publisher | Ministry of Environment, Forest and Climate Change / CPCB |
| Platform | data.gov.in |
| Resource name | Real time Air Quality Index from various locations |
| Resource ID | `3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69` |
| Geographic resolution | Monitoring station |
| Data type | Current pollutant observations |
| Access method | REST API |
| Tested formats | JSON, CSV, XML |

The resource metadata includes a creation date of 8 April 2016. This is the resource metadata creation date, **not proof that historical observations are available from 2016**.

### 2.2 API Testing

The API was tested using JSON, CSV and XML response formats.

| Test | Result |
|---|---|
| JSON request | HTTP 200 |
| CSV request | HTTP 200 |
| XML request | HTTP 200 |
| JSON records | 63 |
| CSV records | 63 |
| Station-filtered records | 7 |
| Exact timestamp filter | 0 records returned |

The API returned 63 records in the initial unfiltered test.

Pagination was implemented with a page size of 10. The records were retrieved using offsets 0, 10, 20, 30, 40, 50 and 60.

The API's station filter returned records for the requested station. However, the exact timestamp filter returned zero records even when using a timestamp observed in the response. This filter behaviour requires further investigation.

**The failed timestamp filter does not establish that historical data is unavailable.**

### 2.3 Available Fields

The API response contains fields including:

- `country`
- `state`
- `city`
- `station`
- `last_update`
- `latitude`
- `longitude`
- `pollutant_id`
- `pollutant_min`
- `pollutant_max`
- `pollutant_avg`

The pollutant identifiers observed include:

- PM2.5
- PM10
- NO2
- SO2
- CO
- OZONE
- NH3

The `pollutant_avg` field represents the average concentration of an individual pollutant. It is **not the overall AQI value**.

The tested response did not contain a separate overall AQI field.

Therefore, pollutant concentrations must not be labelled or interpreted as AQI. Any future AQI calculation would require an approved and documented methodology.

### 2.4 Monitoring Stations Identified

Nine Ghaziabad monitoring stations were found in the initial API response.

| Monitoring station | Latitude | Longitude |
|---|---:|---:|
| Dasna Dehat | 28.684514 | 77.536291 |
| Govindpuram | 28.694528 | 77.494705 |
| Indirapuram | 28.646233 | 77.358075 |
| Loni | 28.757294 | 77.278792 |
| New Tehsil-Loni | 28.737621 | 77.311662 |
| Sanjay Nagar | 28.685382 | 77.453839 |
| Vasundhara | 28.6603346 | 77.3572563 |
| Ved Vihar-Loni | 28.739153 | 77.273668 |
| Wave City | 28.646675 | 77.489049 |

All nine stations had coordinates and timestamps in the inspected response.

### 2.5 Data Quality Inspection

The initial API response contained 63 records.

Inspection identified:

- 9 monitoring stations.
- 7 pollutant types.
- 63 records with valid timestamps.
- 7 missing values in each of the pollutant minimum, maximum and average fields.
- 9 groups of exact duplicate records.

Duplicate verification found that the records within those duplicate groups were identical.

After duplicate removal:

| Attribute | Result |
|---|---:|
| Original records | 63 |
| Exact duplicate records removed | 9 |
| Cleaned records | 54 |

The original response was preserved, and the cleaned output was saved separately.

### 2.6 Temporal Characteristics

The initial inspected response contained observations at a single timestamp:

`2026-12-01 11:00:00`

The live feed was also observed updating at a later hour during subsequent testing.

This indicates that the API provides changing current observations. It does not, by itself, establish a usable historical time series.

The observed timestamp format was:

`DD-MM-YYYY HH:MM:SS`

The API's historical retrieval capability remains unconfirmed.

### 2.7 Current Data Suitability

**Potentially suitable for:**

- Displaying current pollutant concentrations.
- Showing monitoring-station locations on a map.
- Supporting a current air-pollution indicator, subject to a documented methodology.
- Comparing readings across nearby monitoring stations.

**Limitations:**

- No separate overall AQI field was found in the tested response.
- Monitoring stations do not directly represent every location within a locality.
- Some pollutant readings are missing.
- The API's timestamp filtering did not work in the tested request.
- Long-term historical availability has not been established.

---

## 3. Source 2: CPCB Historical AQI CSV

### 3.1 Source Information

A nationwide historical AQI CSV published by CPCB was downloaded and inspected.

| Attribute | Details |
|---|---|
| Publisher | Central Pollution Control Board (CPCB) |
| File | `cpcb_national_historical.csv` |
| Original location | `research/aqi/raw/` |
| Geographic resolution | City |
| Measurement | Monthly maximum AQI |
| Original records | 160 |
| Cities represented | 10 |

### 3.2 Original Dataset Structure

The nationwide CSV contains seven columns:

- `Sl. No.`
- `State/UT`
- `City`
- `Year`
- `Month`
- `Day of Month on which Highest AQI Observed`
- `Maximum AQI value`

The dataset contains 160 records across 10 cities, with 16 records per city.

The represented cities include Ghaziabad, Greater Noida, Noida, Delhi, Faridabad, Gurugram, Patna, Byrnihat, Sri Ganganagar and Muzaffarnagar.

### 3.3 Meaning of the Historical Measurement

Each record represents the **maximum AQI observed on a particular day within a month**.

For example:

- Month: October 2022
- Day of highest AQI: 28
- Maximum AQI: 384

This does not represent the monthly average AQI.

It is also not a continuous daily or hourly time series.

### 3.4 Ghaziabad Historical Extraction

Ghaziabad records were extracted from the nationwide CSV.

| Attribute | Result |
|---|---:|
| Nationwide records | 160 |
| Ghaziabad records extracted | 16 |
| Missing AQI values in Ghaziabad subset | 0 |
| Missing observation dates | 0 |
| Earliest observation | 28 October 2022 |
| Latest observation | 18 January 2026 |

The extracted dataset is saved at:

`research/aqi/processed/cpcb_ghaziabad_historical.csv`

The final standardized file contains six columns:

| Column | Meaning |
|---|---|
| `City` | City name |
| `observation_date` | Date when the monthly maximum was observed |
| `maximum_aqi` | Maximum AQI for that month |
| `geographic_resolution` | `city` |
| `measurement_type` | `monthly_maximum_aqi` |
| `source` | CPCB historical CSV |

### 3.5 Temporal Coverage Limitation

The Ghaziabad subset contains observations for October, November, December and January across the 2022–2026 period.

There are only 16 observations.

It does not provide continuous coverage for all months of each year.

Consequently, this dataset is useful for understanding selected historical pollution peaks, but it is insufficient to represent year-round typical air quality.

### 3.6 Geographic Limitation

The historical records are city-level observations.

All five pilot localities would share the same Ghaziabad-level historical reference if this dataset were used for them.

It cannot distinguish historical air quality between:

- Vasundhara
- Vaishali
- Indirapuram
- Pratap Vihar
- Mohan Nagar

It must not be represented as locality-level or society-level historical data.

### 3.7 Suitability Assessment

**Potentially suitable for:**

- Historical city-level pollution context.
- Descriptive analysis of selected monthly pollution peaks.
- Supporting the documentation of historical air-quality conditions in Ghaziabad.

**Not suitable for:**

- Locality-level historical AQI comparison.
- Monthly average AQI calculation.
- Continuous daily or hourly trend analysis.
- Reliable historical ML training as a locality-specific feature.

---

## 4. Locality Coordinate Research

Candidate coordinates were collected using geocoding for the five pilot localities.

The results are stored in:

`research/aqi/processed/locality_candidates.json`

These coordinates are geocoding candidates, not officially verified locality centroids or administrative boundaries.

Some results refer to specific landmarks or addresses rather than the centre of the entire locality.

Therefore, they were validated before calculating station-to-locality distances.

### Station-to-Locality Coverage Summary

The station-to-locality distance and geographic coverage analysis has been completed in `docs/phase-2/aqi-geographic-coverage.md` (with full 45-pair distances in `backend/research/aqi/processed/aqi_station_locality_distances.csv` and coverage summary in `backend/research/aqi/processed/aqi_locality_coverage.csv`).

| Pilot locality | Nearest station | Distance | Status |
|---|---|---:|---|
| Vasundhara | Vasundhara | 1.827 km | Reasonable coverage |
| Vaishali | Indirapuram | 2.288 km | Limited coverage |
| Indirapuram | Indirapuram | 1.099 km | Reasonable coverage |
| Pratap Vihar | Indirapuram | 5.055 km | Poor coverage |
| Mohan Nagar | Vasundhara | 3.302 km | Poor coverage |

The analysis distinguishes between:

1. The monitoring station's actual location.
2. The locality's representative coordinate or boundary.
3. The distance between the station and locality.
4. Whether the station is a reasonable proxy for that locality.

A nearby station does not automatically guarantee that its readings represent the entire locality.

---

## 5. Overall Source Comparison

| Evaluation criterion | data.gov.in live feed | CPCB historical CSV |
|---|---|---|
| Geographic resolution | Monitoring station | City |
| Data type | Pollutant concentrations | Monthly maximum AQI |
| Historical coverage | Not established | Oct–Jan, 2022–2026 |
| Coordinates | Available | Not available in extracted records |
| Current observations | Yes | No |
| Locality differentiation | Requires spatial analysis | No |
| Overall AQI field | Not found in tested response | Yes, maximum AQI |
| Historical ML suitability | Not established | Poor for locality-specific ML |

---

## 6. Research Conclusion

Two useful but different AQI data sources have been identified.

**data.gov.in live feed** provides current pollutant concentration readings at monitoring stations. It is a potential source for current air-pollution assessment, subject to station coverage and a documented indicator methodology.

**CPCB historical CSV** provides city-level monthly maximum AQI observations. It provides some historical context for Ghaziabad but is too sparse and geographically coarse for reliable locality-level historical modelling.

The sources must remain separate because they represent different measurements and geographic resolutions.

No AQI scoring formula or weights have been finalized during this investigation.

---

## 7. Current Implementation Artifacts

### Raw data

- `research/aqi/raw/aqi_all_records.json`
- `research/aqi/raw/cpcb_national_historical.csv`

### Processed data

- `research/aqi/processed/aqi_cleaned.json`
- `research/aqi/processed/aqi_sample.csv`
- `research/aqi/processed/cpcb_ghaziabad_historical.csv`
- `research/aqi/processed/locality_candidates.json`
- `backend/research/aqi/processed/validated_localities.json`
- `backend/research/aqi/processed/aqi_station_locality_distances.csv`
- `backend/research/aqi/processed/aqi_locality_coverage.csv`

### Research and processing scripts

- `research/aqi/test_aqi_api.py`
- `research/aqi/test_aqi_formats.py`
- `research/aqi/inspect_aqi_data.py`
- `research/aqi/check_aqi_duplicates.py`
- `research/aqi/verify_duplicate_records.py`
- `research/aqi/clean_aqi_data.py`
- `research/aqi/prepare_aqi_sample.py`
- `research/aqi/extract_ghaziabad_history.py`
- `research/aqi/analyze_aqi_temporal.py`
- `research/aqi/find_locality_coordinates.py`
- `backend/research/aqi/calculate_station_locality_distances.py`

### Documentation

- `docs/phase-2/aqi-research.md`
- `docs/phase-2/aqi-geographic-coverage.md`

---

## 8. Pending Tasks

- [x] Verify candidate locality coordinates.
- [x] Calculate distances between the nine monitoring stations and five pilot localities.
- [x] Assess whether each locality has a reasonable monitoring-station proxy.
- [ ] Investigate whether CPCB provides historical station-level observations through another accessible source.
- [ ] Confirm the historical observation period and frequency for any additional source.
- [ ] Record AQI source limitations in the overall data-quality framework.
- [ ] Complete the AQI entry in the locality data coverage report.
- [ ] Complete the AQI temporal alignment assessment against available real-estate price data.

**Research status:** Initial source investigation, sample-data inspection, and geographic coverage analysis completed. Historical station-level source investigation and cross-dataset Phase 2 reporting remain pending.