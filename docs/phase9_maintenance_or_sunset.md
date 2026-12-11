# Phase 9 — Task 9.4: Maintenance-or-Sunset & Link-Rot Commitment

**Document ID:** `docs/phase9_maintenance_or_sunset.md`  
**Date:** `2026-12-11`  

---

## 1. Explicit Decision: **Option B — Sunset & Archived Mode (Default), with Bounded 3-Month Pilot Window**

Because this is a two-developer portfolio and research project without permanent funding or 24/7 staffing, the project **does not** commit to indefinite live maintenance.

1. **Active Pilot Window (If Hosted):** Maximum `3 months` on a low-cost single-node VPS (`~$4.50–$6.00/month`, funded by Developer 1 & Developer 2) with shared 5-working-day issue acknowledgement (`GET /api/v1/issues`) and monthly `health_monitor.py` + `ops_cli.py check-quality` checks.
2. **Automatic Sunset / Default Unavailability Rule:** At the end of the 3-month pilot—or immediately if neither developer can respond to issue reports or perform required checks—the platform **switches to Archived Read-Only Mode**.

---

## 2. Archived Mode Specification

When archived mode is active:
- **Prominent Banner Required:**
  > `"Data as of 2026-12-11 — this platform is archived and is no longer being updated."`
- **Archive Location & Static Fallback:** `static_fallback/index.html` + `static_fallback/public_snapshot.json` (zero database dependency, retains dataset observation dates, `SOURCE_UNAVAILABLE` disclosures, methodology/sources links, and required attributions).
- **Link-Rot Protection:** `README.md` must never present an expired URL as live; once pilot hosting ends, `README.md` directs readers to the tagged GitHub release, `static_fallback/index.html`, and `./scripts/demo_local.sh`.
- **Schedule:**
  - *Archive Activation Date:* Immediately at end of 3-month pilot (or `2026-12-11` for current `Internal Demonstration` static distribution).
  - *Snapshot Date:* `2026-12-11` (`v0.1-frozen`).
  - *Responsibility for Archive Activation:* Developer 1 (Technical Lead) with Developer 2 verification.
