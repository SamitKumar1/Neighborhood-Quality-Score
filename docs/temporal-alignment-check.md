# Temporal Alignment Check

Use this document during Phase 2 source evaluation to determine whether candidate datasets describe compatible time periods. Complete one record per indicator/source pair using actual source files, API responses, or publisher documentation. Do not infer historical availability from a source's general launch date.

## Purpose

Indicators may update at different rates and refer to different periods. For example, an AQI reading may be hourly, crime statistics annual, green-cover imagery seasonal, and property prices quarterly. Combining these values without recording their reference periods can make comparisons misleading and can introduce future information into historical analysis.

This check records the time covered by each source, whether observations overlap, and whether the data is suitable for a proposed analysis. It does not approve indicators, establish score weights, or guarantee that data is statistically comparable.

## Temporal alignment record

| Field | What to record |
|---|---|
| Indicator | Exact indicator/measure, e.g. station AQI or reported crime rate |
| Data source | Publisher, dataset/feed, version, and source URL |
| Locality / geography | Locality and actual source geography (station, district, locality, polygon, etc.) |
| Earliest available period | Earliest period verified in the collected data, using an explicit date/quarter/year |
| Latest available period | Most recent usable period verified, including retrieval date |
| Temporal frequency | Native observation frequency and any aggregation applied (hourly, daily, quarterly, annual, etc.) |
| Period meaning | Instantaneous timestamp, interval average, cumulative period, fiscal year, calendar year, image acquisition date/season, or other definition |
| Continuity and gaps | Missing intervals, outages, methodology breaks, boundary changes, and known revisions |
| Comparable history | Period during which this source and required comparator/outcome data overlap with usable observations |
| Lag / publication delay | Delay between the observation period and source publication, if known |
| Alignment rule | How values will be matched to a common reference date/period; include aggregation/window and freshness limit |
| ML eligibility | Yes, Conditional, or No for the specific proposed prediction task |
| Reason and caveats | Evidence supporting eligibility and remaining limitations |
| Reviewed by / date | Reviewer and date of verification |

## Review rules

1. Preserve the source observation date or start/end period. Store collection time separately from observation time.
2. Do not treat an instantaneous reading as representative of a full day, quarter, or year unless an explicit aggregation method is applied and documented.
3. Align comparisons to a stated common period. Record any resampling, averaging, carry-forward, or lag rule; avoid silently carrying stale observations forward.
4. Check for seasonal effects, publication lag, gaps, revisions, and changes in measurement method or geographic boundaries.
5. For historical prediction/backtesting, only use information that would have been available at the prediction date. Prevent look-ahead leakage from later releases or revised values.
6. Property-price periods must be explicit (for example, calendar quarter and transaction/listing basis). Do not combine price observations with the Current Quality Score; real-estate analysis is a separate output.
7. Geographic compatibility is also required: matching date ranges do not make station, district, and locality data equivalent. Preserve the source resolution as described in `database-design.md`.
8. Mark ML eligibility **Conditional** when useful data exists but overlap, sample size, source consistency, publication lag, or geography requires further validation. Mark **No** when a defensible aligned history is unavailable.

## Blank review table

| Indicator | Source | Geography / resolution | Earliest verified period | Latest verified period | Frequency / period meaning | Gaps, lag, or breaks | Comparable history | Alignment rule | ML eligibility | Reason / reviewer / date |
|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |  |  |  |

## Current status

No source-specific temporal ranges have been verified in this document yet. Populate the table from the actual candidate datasets documented in `data-source-research.md` and the indicator research files under `phase-2/`. Do not mark an indicator as historically comparable or ML-eligible until the overlap and alignment rule have been checked.

## ML Eligibility Rules
- **Yes:** Sufficient historical overlap with property prices, comparable measurements, appropriate geographic coverage, usable data.
- **Conditional:** Some historical overlap exists, but gaps, inconsistent frequency, or geographic limits need handling.
- **No:** Historical data starts too late, cannot be reliably retrieved, or isn't comparable. *(Note: Can still be used for Current Quality Score, just not historical ML training.)*

| Indicator | Data source | Earliest available period | Latest available period | Temporal frequency | Geographic resolution | Continuity | Earliest price-data period | Historical overlap | ML eligibility | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AQI | Pending | — | — | — | — | — | — | — | Pending | — |
| Crime | Pending | — | — | — | — | — | — | — | Pending | — |
| Schools | Pending | — | — | — | — | — | — | — | Pending | — |
| Healthcare | Pending | — | — | — | — | — | — | — | Pending | — |
| Green cover | Pending | — | — | — | — | — | — | — | Pending | — |
| Water | Pending | — | — | — | — | — | — | — | Pending | — |
| Power | Pending | — | — | — | — | — | — | — | Pending | — |
| Metro / Infrastructure | Pending | — | — | — | — | — | — | — | Pending | — |
| Property prices | Pending | — | — | — | — | — | — | — | Pending | — |