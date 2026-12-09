# Phase 4 — UI/UX Design Specification

**Date:** 2026-12-10  
**Target Persona:** NCR homebuyer researching residential localities around Ghaziabad with explicit transparency about evidence quality and missing data.

---

## 1. Visual Design System

- **Palette & Typography**: Defined in `frontend/src/styles/tokens.css` and `frontend/src/index.css` using `--nqs-font-sans`, `--nqs-bg-page`, `--nqs-ink-primary`, `.tabular-nums` numeric alignment, slate neutral surfaces, deep navy `#1e3a5f` brand accents, and semantic badge tones (`high` emerald, `medium` amber, `low` rose, `info` blue, `unavailable` dashed slate).
- **No Misleading Numerics**:
  - No unapproved Current Quality Score or Future Infrastructure Score dial/rank is rendered.
  - Missing values render as `NULL` / `Unavailable` (never `0`).
  - `Water Availability` and `Power Reliability` display exact wording: `Status: Not yet available — data collection and methodology pending.`

---

## 2. Charting & Spatial Visualization Rules

- **Single Charting Library**: Plotly (`plotly.js-dist-min`) across `TimeSeriesChart`, `DistributionChart`, and `ComparisonBarChart`.
  - `TimeSeriesChart` enforces `connectgaps: false` so missing pollutant days and trailing `NHB HPI@Market` quarters remain visible gaps.
  - `ComparisonBarChart` enforces single-unit axes (`facilities`, `km`, `% vegetated`, `features`).
- **MapLibre GL JS**:
  - Canonical locality reference points without fabricated polygon boundaries.
  - Mohan Nagar (`node:6397652318`) rendered with distinct `low`-confidence rose marker and warning banners.
  - Operational Metro (`#2563eb`) and RRTS (`#7c3aed`) remain visually separated from dashed/hollow `Future Infrastructure (Proposed)` overlays (`INFRA-08`, `INFRA-09`).

---

## 3. Responsive Breakpoints & Print UX

- **Desktop (`>= 1024px`)**: Inline 6-link navigation + search bar + `BackendStatus`, 3-to-4 column indicator grids, `3:1` Map + Feature/Layer inspector layout.
- **Tablet (`768px–1023px`)**: Horizontally scrollable nav strip, 2-column card grids, `460px` map canvas, `overflow-x-auto` tables.
- **Mobile (`< 768px`)**: Collapsible `"Menu"` toggle rendering mobile `LocalitySearch` and 2-column nav grid (`Header.tsx`), single-column stacked cards, `380px` map container.
- **Print / PDF Export (`@media print` in `index.css`)**: Hides `.no-print`, header, and footer elements; applies `break-inside: avoid` across all 15 sections of `/report/:id`.
