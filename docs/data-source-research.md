# Master Data-Source Research Register

## Status Definitions
- **Verified:** Data successfully accessed and its actual contents inspected.
- **Conditional:** Source appears useful but has unresolved access, coverage, or licensing questions.
- **Deferred:** Potentially useful later, but not suitable for current V1 implementation.
- **Rejected:** Unusable or insufficiently reliable for our purpose.

> Rule: Never mark a source as Verified just because you found its website.

---

## Template (Copy this block for every new source)

### [Indicator] — [Source Name]
- **Status:** Conditional / Verified / Deferred / Rejected
- **Indicator:** 
- **Source name:** 
- **Source URL:** 
- **Publisher:** 
- **Data format:** (CSV, JSON, API, PDF, GeoJSON, HTML table, etc.)
- **Geographic resolution:** (Station, locality, police station, district, etc.)
- **Locality coverage:** (Which of Vasundhara, Vaishali, Indirapuram, Pratap Vihar, Mohan Nagar are covered?)
- **Historical availability:** (Earliest actual retrievable date – latest date)
- **Update frequency:** (Hourly, daily, monthly, quarterly, annual)
- **Collection method:** (API, download, manual, etc.)
- **Licensing:** (Public, ODbL, commercial allowed/restricted, unclear)
- **Reliability:** (High / Medium / Low + brief reason)
- **Limitations:**

### AQI — [Source Name, e.g., CPCB]
- **Status:** Conditional *(keep Conditional until Dev 1 downloads and verifies a sample)*
- **Indicator:** Air Quality (AQI, PM2.5, PM10)
- **Source name:** 
- **Source URL:** 
- **Publisher:** 
- **Data format:** (e.g., CSV / JSON / API / Web table)
- **Geographic resolution:** Station
- **Locality coverage:** Ghaziabad stations (exact distance to 5 pilot localities pending Dev 1 calculation)
- **Historical availability:** (e.g., Earliest date tested – latest date)
- **Update frequency:** 
- **Collection method:** 
- **Licensing:** 
- **Reliability:** 
- **Limitations:** (e.g., station-level not locality-level, missing hours, sensor downtime)