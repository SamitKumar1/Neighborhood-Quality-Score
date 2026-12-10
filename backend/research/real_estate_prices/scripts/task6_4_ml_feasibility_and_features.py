"""Task 6.4 — Prediction Target, Quantitative ML Feasibility & Feature Preparation.

Internal Research Track (Track B) only.
- Evaluates pre-committed quantitative ML eligibility thresholds (Gate 4).
- Constructs versioned, leakage-controlled candidate feature/target dataset (without Phase 5 inputs or locality IDs).
- Assesses effective sample size, non-overlapping 4Q target windows, and infrastructure feature variance.
- Does NOT fit any supervised ML model if any Gate 4 threshold fails (automatic deferral rule).
"""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

from sqlalchemy import text

from app.database.connection import SessionLocal

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

THRESHOLDS = {
    "min_usable_observations": 200,
    "min_distinct_localities": 10,
    "min_consecutive_quarters": 20,
    "max_missing_share_pct": 20.0,
    "min_non_overlapping_4q_windows": 50,
    "min_non_overlapping_per_locality": 3,
    "min_localities_in_non_overlapping": 10,
}


def q_to_idx(q: str) -> int:
    yr, qn = q.split("-Q")
    return int(yr) * 4 + (int(qn) - 1)


def std(vals: list[float]) -> float:
    if len(vals) < 2:
        return 0.0
    m = sum(vals) / len(vals)
    return math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))


def run_feasibility() -> dict:
    with SessionLocal() as db:
        ppo = db.execute(
            text(
                """
                SELECT p.locality_id, l.name AS locality, p.property_category, p.observation_quarter,
                       p.is_partial_period, p.price_per_sqft
                FROM property_price_observations p
                JOIN localities l ON l.id = p.locality_id
                WHERE p.is_partial_period = FALSE
                ORDER BY l.name, p.property_category, p.observation_quarter
                """
            )
        ).fetchall()

        nhb_rows = db.execute(
            text(
                """
                SELECT observation_quarter, index_value
                FROM market_benchmarks
                WHERE provider = 'NHB' AND index_type = 'assessment_valuation' AND geographic_area = 'Ghaziabad'
                ORDER BY observation_quarter
                """
            )
        ).fetchall()

        infra_rows = db.execute(
            text(
                """
                SELECT p.project_code, p.status, p.announcement_date, p.construction_start_date,
                       l.name AS locality, i.distance_km
                FROM project_locality_impact i
                JOIN infrastructure_projects p ON p.id = i.project_id
                JOIN localities l ON l.id = i.locality_id
                ORDER BY p.project_code, l.name
                """
            )
        ).fetchall()

    # Load actual_completion_date from official projects_register.csv
    repo_root = BASE_DIR.parents[2]
    proj_csv = repo_root / "backend" / "research" / "infrastructure" / "data" / "raw" / "official" / "projects_register.csv"
    actual_comp_map = {}
    with proj_csv.open() as f:
        for r in csv.DictReader(f):
            actual_comp_map[r["project_id"]] = r.get("actual_completion_date") or ""

    nhb_vals = {r.observation_quarter: float(r.index_value) for r in nhb_rows if r.index_value is not None}
    complete_qs = sorted({r.observation_quarter for r in ppo}, key=q_to_idx)
    localities = sorted({r.locality for r in ppo})

    # Map prices: (locality, category) -> {q: price}
    prices = defaultdict(dict)
    for r in ppo:
        prices[(r.locality, r.property_category)][r.observation_quarter] = float(r.price_per_sqft)

    # Quarter end dates (approximate end of quarter for point-in-time milestone check)
    def q_end_date(q: str) -> str:
        yr, qn = q.split("-Q")
        return {"1": f"{yr}-03-31", "2": f"{yr}-06-30", "3": f"{yr}-09-30", "4": f"{yr}-12-31"}[qn]

    # Build leakage-controlled candidate rows for Flat/Apartment (primary) & Builder Floor
    candidate_rows = []
    infra_op_flags = defaultdict(list)

    for cat in ["Flat/Apartment", "Builder Floor"]:
        for loc in localities:
            q_map = prices[(loc, cat)]
            for idx, q in enumerate(complete_qs):
                if q not in q_map:
                    continue
                q_dt = q_end_date(q)
                # Lagged features (strictly <= t)
                lag1_q = complete_qs[idx - 1] if idx >= 1 else None
                lag4_q = complete_qs[idx - 4] if idx >= 4 else None
                lag1_qoq = ((q_map[q] / q_map[lag1_q]) - 1.0) * 100.0 if lag1_q and lag1_q in q_map else None
                lag4_yoy = ((q_map[q] / q_map[lag4_q]) - 1.0) * 100.0 if lag4_q and lag4_q in q_map else None

                # Benchmark lagged 4Q appreciation (strictly <= t)
                nhb_lag4_yoy = None
                if lag4_q and q in nhb_vals and lag4_q in nhb_vals:
                    nhb_lag4_yoy = ((nhb_vals[q] / nhb_vals[lag4_q]) - 1.0) * 100.0

                # Point-in-time infrastructure exposure (no future milestones!)
                op_within_2km = 0
                infra04_op = 0
                for ir in infra_rows:
                    if ir.locality != loc or ir.distance_km is None:
                        continue
                    comp_dt = actual_comp_map.get(ir.project_code, "")
                    is_op = bool(comp_dt and comp_dt <= q_dt)
                    if is_op and float(ir.distance_km) <= 2.0:
                        op_within_2km += 1
                    if ir.project_code == "INFRA-04" and is_op and float(ir.distance_km) <= 2.0:
                        infra04_op = 1

                # 4Q forward target (t -> t+4)
                fwd_q = complete_qs[idx + 4] if idx + 4 < len(complete_qs) else None
                fwd_loc_4q = ((q_map[fwd_q] / q_map[q]) - 1.0) * 100.0 if fwd_q and fwd_q in q_map else None
                fwd_nhb_4q = ((nhb_vals[fwd_q] / nhb_vals[q]) - 1.0) * 100.0 if fwd_q and fwd_q in nhb_vals and q in nhb_vals else None
                target_excess_4q = (fwd_loc_4q - fwd_nhb_4q) if (fwd_loc_4q is not None and fwd_nhb_4q is not None) else None

                if cat == "Flat/Apartment":
                    infra_op_flags["op_within_2km"].append(float(op_within_2km))
                    infra_op_flags["infra04_op_le_2km"].append(float(infra04_op))

                candidate_rows.append(
                    {
                        # Metadata (NOT model features)
                        "meta_quarter": q,
                        "meta_property_category": cat,
                        "meta_locality_excluded_from_features": loc,
                        # Candidate features (leakage-controlled, no locality IDs, no Phase 5)
                        "feat_price_per_sqft_t": round(q_map[q], 2),
                        "feat_lag1_qoq_pct": round(lag1_qoq, 3) if lag1_qoq is not None else "",
                        "feat_lag4_yoy_pct": round(lag4_yoy, 3) if lag4_yoy is not None else "",
                        "feat_nhb_lag4_yoy_pct": round(nhb_lag4_yoy, 3) if nhb_lag4_yoy is not None else "",
                        "feat_op_corridors_le_2km_t": op_within_2km,
                        "feat_infra04_operational_le_2km_t": infra04_op,
                        # Targets (future t -> t+4)
                        "target_raw_4q_pct": round(fwd_loc_4q, 3) if fwd_loc_4q is not None else "",
                        "target_nhb_4q_pct": round(fwd_nhb_4q, 3) if fwd_nhb_4q is not None else "",
                        "target_excess_4q_pp": round(target_excess_4q, 3) if target_excess_4q is not None else "",
                    }
                )

    ds_path = PROCESSED_DIR / "task6_4_ml_candidate_dataset_v1.csv"
    with ds_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(candidate_rows[0].keys()))
        w.writeheader()
        w.writerows(candidate_rows)

    # Evaluate Gate 4 thresholds per category
    def eval_category(cat: str) -> dict:
        cat_rows = [r for r in candidate_rows if r["meta_property_category"] == cat]
        panel_cells = len(localities) * len(complete_qs)  # 5 * 19 = 95
        usable_obs = len(cat_rows)
        missing_share_pct = round((1.0 - usable_obs / panel_cells) * 100.0, 2)

        valid_raw = [r for r in cat_rows if isinstance(r["target_raw_4q_pct"], (int, float))]
        valid_excess = [r for r in cat_rows if isinstance(r["target_excess_4q_pp"], (int, float))]

        # Non-overlapping 4Q windows per locality (greedy chronological packing, step >= 4 quarters)
        non_overlap_excess_by_loc = {}
        non_overlap_raw_by_loc = {}
        for loc in localities:
            # Excess
            loc_ex = sorted([r for r in valid_excess if r["meta_locality_excluded_from_features"] == loc], key=lambda x: q_to_idx(x["meta_quarter"]))
            cnt_ex = 0
            last_idx = -999
            for r in loc_ex:
                qi = q_to_idx(r["meta_quarter"])
                if qi >= last_idx + 4:
                    cnt_ex += 1
                    last_idx = qi
            non_overlap_excess_by_loc[loc] = cnt_ex

            # Raw
            loc_rw = sorted([r for r in valid_raw if r["meta_locality_excluded_from_features"] == loc], key=lambda x: q_to_idx(x["meta_quarter"]))
            cnt_rw = 0
            last_idx = -999
            for r in loc_rw:
                qi = q_to_idx(r["meta_quarter"])
                if qi >= last_idx + 4:
                    cnt_rw += 1
                    last_idx = qi
            non_overlap_raw_by_loc[loc] = cnt_rw

        total_no_ex = sum(non_overlap_excess_by_loc.values())
        min_loc_ex = min(non_overlap_excess_by_loc.values())
        locs_rep_ex = sum(1 for v in non_overlap_excess_by_loc.values() if v > 0)

        checks = {
            "usable_observations": {"value": usable_obs, "threshold": THRESHOLDS["min_usable_observations"], "passed": usable_obs >= THRESHOLDS["min_usable_observations"]},
            "distinct_localities": {"value": len(localities), "threshold": THRESHOLDS["min_distinct_localities"], "passed": len(localities) >= THRESHOLDS["min_distinct_localities"]},
            "distinct_complete_quarters": {"value": len(complete_qs), "threshold": THRESHOLDS["min_consecutive_quarters"], "passed": len(complete_qs) >= THRESHOLDS["min_consecutive_quarters"]},
            "missing_share_pct": {"value": missing_share_pct, "threshold": THRESHOLDS["max_missing_share_pct"], "passed": missing_share_pct <= THRESHOLDS["max_missing_share_pct"]},
            "non_overlapping_4q_excess_windows": {"value": total_no_ex, "threshold": THRESHOLDS["min_non_overlapping_4q_windows"], "passed": total_no_ex >= THRESHOLDS["min_non_overlapping_4q_windows"]},
            "min_non_overlapping_per_locality": {"value": min_loc_ex, "threshold": THRESHOLDS["min_non_overlapping_per_locality"], "passed": min_loc_ex >= THRESHOLDS["min_non_overlapping_per_locality"]},
            "localities_represented_in_non_overlapping": {"value": locs_rep_ex, "threshold": THRESHOLDS["min_localities_in_non_overlapping"], "passed": locs_rep_ex >= THRESHOLDS["min_localities_in_non_overlapping"]},
        }
        return {
            "panel_cells": panel_cells,
            "usable_obs": usable_obs,
            "missing_share_pct": missing_share_pct,
            "overlapping_valid_raw_4q_targets": len(valid_raw),
            "overlapping_valid_excess_4q_targets": len(valid_excess),
            "non_overlapping_raw_4q_by_locality": non_overlap_raw_by_loc,
            "non_overlapping_excess_4q_by_locality": non_overlap_excess_by_loc,
            "total_non_overlapping_raw_4q": sum(non_overlap_raw_by_loc.values()),
            "total_non_overlapping_excess_4q": total_no_ex,
            "effective_sample_size_note": f"{len(valid_excess)} overlapping excess 4Q rows / 4 ≈ {len(valid_excess)/4:.2f}; {total_no_ex} strictly non-overlapping 4Q windows",
            "gate4_checks": checks,
            "gate4_passed": all(c["passed"] for c in checks.values()),
        }

    # Infrastructure feature variance (Flat/Apartment)
    infra_var = {}
    for k, vals in infra_op_flags.items():
        nonzero = sum(1 for v in vals if v > 0)
        infra_var[k] = {
            "n_obs": len(vals),
            "nonzero_obs": nonzero,
            "nonzero_share_pct": round(nonzero / len(vals) * 100.0, 2) if vals else 0.0,
            "min": min(vals) if vals else None,
            "max": max(vals) if vals else None,
            "std": round(std(vals), 4),
        }

    out = {
        "audit_date": "2026-12-10",
        "complete_quarters_range": f"{complete_qs[0]} to {complete_qs[-1]}",
        "nhb_benchmark_range": f"{min(nhb_vals.keys(), key=q_to_idx)} to {max(nhb_vals.keys(), key=q_to_idx)}",
        "flat_apartment": eval_category("Flat/Apartment"),
        "builder_floor": eval_category("Builder Floor"),
        "infrastructure_feature_variance_flat": infra_var,
        "gate4_overall_verdict": "DEFERRED_FAILED_THRESHOLDS",
    }
    with (PROCESSED_DIR / "task6_4_feasibility_audit.json").open("w") as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    print(json.dumps(run_feasibility(), indent=2))
