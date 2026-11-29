# Scoring Methodology

This document is the contract for how indicator values become neighborhood scores. Version any material change and retain the methodology version with every published result.

## Phase 1 principles

- Indicators use different units and scales (for example, AQI, distance, and facility counts), so raw values cannot be meaningfully added together.
- Normalize eligible indicator values to a common scale before combining them. The normalization method and reference population/period must be documented before production scoring.
- Indicators have direction: higher values may be favorable (such as green cover) or unfavorable (such as pollution). Normalization must account for the declared direction.
- Missing, unavailable, or suppressed data must remain missing and must not be treated as zero. Its treatment in any score must be explicit.
- Every displayed score component must be traceable to the source measurements, their geographic resolution, observation dates/periods, and the methodology version used.
- Display data coverage and confidence alongside scores so users can judge completeness and uncertainty.

**Weights are not finalized in Phase 1.** No numerical indicator or domain weights should be treated as approved until explicitly agreed and documented.

## Proposed scoring pipeline
1. Select source observations for a declared neighborhood and reference period.
2. Validate units, ranges, timestamps, and geographic coverage.
3. Transform each indicator to a common 0–100 scale, accounting for directionality and documented caps.
4. Aggregate indicators into domain scores using weights only after they are agreed and published.
5. Aggregate domain scores into the overall score using weights only after they are agreed and published.
6. Report coverage/confidence alongside the score; do not imply precision beyond input data.

## Decisions required before production
- Geographic unit and boundary vintage
- Normalization method and reference population/period
- Indicator and domain weights
- Outlier and winsorization policy
- Missing, stale, and suppressed value policy
- Minimum coverage required to publish a score
- Rounding and score display rules

## Transparency requirements
Show component scores, indicator values, reference periods, sources, data coverage, and methodology version. Preserve enough input and configuration data to reproduce each result.
