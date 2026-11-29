# Project Decisions

Use the requested fields for each major decision. “Pending” means the decision is documented as the current proposal but has not been confirmed by both developers.

## Open decisions

- Reconcile the pilot locality lists in `docs/data-sources.md` and `docs/database-design.md`.
- Confirm source licensing, refresh cadence, and geographic coverage before data ingestion.
- Approve indicator shortlist, normalization, weights, missing/stale data handling, and minimum coverage rules.
- Confirm frontend package manager and backend migration workflow.

## Records

### V1 locality scoring unit

**Decision:**
Use one locality as the V1 scoring unit; do not introduce grid cells in V1.

**Reason:**
Locality-level comparison matches the homebuyer use case and avoids implying greater precision than source data supports.

**Alternatives considered:**
Locality scoring or 500 m × 500 m grid-cell scoring.

**Limitations:**
Locality boundaries may be unavailable or differ between administrative definitions and common real-estate usage. Pilot locality lists also need reconciliation.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Geographic resolution and provenance on Measurements

**Decision:**
Store the source's geographic resolution on each Measurement. Retain explicit source-station and source-district foreign keys where applicable. Support instantaneous observations or period-based observations, exclusively.

**Reason:**
The locality a value is displayed for may differ from the geography where it was measured or reported. Observation periods are needed for statistics such as quarterly property prices.

**Alternatives considered:**
Store only the locality receiving the value, or preserve source geography and observation time/period separately.

**Limitations:**
This initial model does not define dedicated historical property-price or prediction entities. Data quality and missingness policies still require implementation decisions.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Monitoring stations and locality mapping

**Decision:**
Treat Monitoring Stations as independent geographical entities. Use Station-Locality Mapping to store the association, assignment method, and distance.

**Reason:**
One station may inform multiple localities, and each locality may have multiple candidate stations. The mapping supports transparent distance disclosure.

**Alternatives considered:**
Store one station directly on each locality or model the many-to-many relationship through a mapping entity.

**Limitations:**
Station selection methodology and mapping validity/history need to be defined. Distance alone does not establish representativeness.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Infrastructure project locality impacts

**Decision:**
Represent Infrastructure Projects and Localities as a many-to-many relationship through Project-Locality Impact.

**Reason:**
A single project such as the RRTS corridor can affect multiple localities, each with a different distance and impact description; each locality can be affected by multiple projects.

**Alternatives considered:**
Duplicate a project record for each locality or use a junction entity.

**Limitations:**
For linear projects, distance must refer to a meaningful station, interchange, or segment. Project status and evidence need source verification.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Separate current, future, and real-estate outputs

**Decision:**
Keep Current Quality Score, Future Score, and Real Estate Growth Outlook independent. Do not include property appreciation in the Current Quality Score.

**Reason:**
Present-day livability, expected infrastructure effects, and price appreciation are different concepts and require different evidence.

**Alternatives considered:**
Combine all dimensions into one score or report independent outputs.

**Limitations:**
The initial conceptual entity set does not include dedicated score-result, property-price series, or prediction entities.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29

### Phase 1 scoring principles and weights

**Decision:**
Normalize indicators before combining them, account for positive and negative directionality, keep missing data distinct from zero, retain traceability to source measurements, and display coverage and confidence. Do not finalize numerical weights in Phase 1.

**Reason:**
Indicators use different units and have differing effects; transparent, reproducible scoring requires normalization, provenance, and visible uncertainty.

**Alternatives considered:**
Combine raw values or agree numerical weights before the indicator set and data coverage are validated.

**Limitations:**
Normalization methods, reference populations, weights, and publication thresholds remain open decisions.

**Agreed by:**
Pending Developer 1 and Developer 2 review.

**Date:**
2026-11-29
