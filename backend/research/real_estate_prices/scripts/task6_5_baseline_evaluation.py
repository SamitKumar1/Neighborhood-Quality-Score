"""Task 6.5 — Baseline Evaluation & Documented ML Deferral (Track B Internal Research).

Because Gate 4 failed in Task 6.4:
- Ridge regression & XGBoost fitting are DEFERRED / NOT ATTEMPTED.
- Evaluates only the 3 simple parameter-free/training-mean baselines on non-overlapping
  4Q excess appreciation windows (Flat/Apartment, NHB RESIDEX HPI@Assessment aligned).
- Produces baseline metrics (MAE, RMSE, directional accuracy) and LOLO breakdown
  for internal documentation only; no numerical outlook is published.
"""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DATASET_CSV = PROCESSED_DIR / "task6_4_ml_candidate_dataset_v1.csv"


def q_to_idx(q: str) -> int:
    yr, qn = q.split("-Q")
    return int(yr) * 4 + (int(qn) - 1)


def calc_metrics(y_true: list[float], y_pred: list[float]) -> dict:
    n = len(y_true)
    if n == 0:
        return {"n": 0, "mae_pp": None, "rmse_pp": None, "directional_acc_pct": None}
    errs = [yt - yp for yt, yp in zip(y_true, y_pred)]
    mae = sum(abs(e) for e in errs) / n
    rmse = math.sqrt(sum(e ** 2 for e in errs) / n)
    dir_hits = sum(
        1 for yt, yp in zip(y_true, y_pred)
        if (yt > 0 and yp > 0) or (yt < 0 and yp < 0) or (yt == 0 and yp == 0)
    )
    return {
        "n": n,
        "mae_pp": round(mae, 3),
        "rmse_pp": round(rmse, 3),
        "directional_acc_pct": round(dir_hits / n * 100.0, 1),
    }


def run_baselines() -> dict:
    with DATASET_CSV.open() as f:
        rows = list(csv.DictReader(f))

    flat_rows = [
        {
            "locality": r["meta_locality_excluded_from_features"],
            "quarter": r["meta_quarter"],
            "q_idx": q_to_idx(r["meta_quarter"]),
            "y_excess": float(r["target_excess_4q_pp"]),
        }
        for r in rows
        if r["meta_property_category"] == "Flat/Apartment" and r["target_excess_4q_pp"] != ""
    ]

    # Chronological greedy non-overlapping 4Q packing per locality (matches Task 6.4: 15 windows)
    by_loc = defaultdict(list)
    for r in flat_rows:
        by_loc[r["locality"]].append(r)

    localities = sorted(by_loc.keys())
    no_rows = []
    windows_by_loc = {}
    for loc in localities:
        loc_sorted = sorted(by_loc[loc], key=lambda x: x["q_idx"])
        picked = []
        last_idx = -999
        for r in loc_sorted:
            if r["q_idx"] >= last_idx + 4:
                picked.append(r)
                last_idx = r["q_idx"]
        no_rows.extend(picked)
        windows_by_loc[loc] = [r["quarter"] for r in picked]

    # Chronological split:
    # Train: window 0 (2022-Q1 -> 2023-Q1, n=5)
    # Test (non-overlapping): windows 1 & 2 (2023-Q1/Q2 -> 2024-Q1/Q2 and 2024-Q1/Q2 -> 2025-Q1/Q2, n=10)
    train_rows = [r for loc in localities for r in no_rows if r["locality"] == loc][:1]  # placeholder
    train_rows = []
    test_2_rows = []
    test_embargo_rows = []
    pers_pairs_2 = []
    pers_pairs_embargo = []

    for loc in localities:
        loc_picked = [r for r in no_rows if r["locality"] == loc]
        train_rows.append(loc_picked[0])
        test_2_rows.extend(loc_picked[1:])
        pers_pairs_2.append((loc_picked[1]["y_excess"], loc_picked[0]["y_excess"]))
        pers_pairs_2.append((loc_picked[2]["y_excess"], loc_picked[1]["y_excess"]))
        test_embargo_rows.append(loc_picked[2])
        pers_pairs_embargo.append((loc_picked[2]["y_excess"], loc_picked[1]["y_excess"]))

    mean_train = sum(r["y_excess"] for r in train_rows) / len(train_rows)

    y_true_2 = [r["y_excess"] for r in test_2_rows]
    pred_zero_2 = [0.0] * len(y_true_2)
    pred_pers_2 = [p for _, p in pers_pairs_2]
    pred_mean_2 = [mean_train] * len(y_true_2)

    y_true_emb = [r["y_excess"] for r in test_embargo_rows]
    pred_zero_emb = [0.0] * len(y_true_emb)
    pred_pers_emb = [p for _, p in pers_pairs_embargo]
    pred_mean_emb = [mean_train] * len(y_true_emb)

    # LOLO across all 15 non-overlapping windows
    lolo_true, lolo_zero, lolo_mean = [], [], []
    lolo_by_loc = {}
    for held_out in localities:
        tr_vals = [r["y_excess"] for r in no_rows if r["locality"] != held_out]
        tr_mean = sum(tr_vals) / len(tr_vals)
        te_vals = [r["y_excess"] for r in no_rows if r["locality"] == held_out]
        lolo_true.extend(te_vals)
        lolo_zero.extend([0.0] * len(te_vals))
        lolo_mean.extend([tr_mean] * len(te_vals))
        lolo_by_loc[held_out] = {
            "windows": windows_by_loc[held_out],
            "benchmark_zero": calc_metrics(te_vals, [0.0] * len(te_vals)),
            "historical_mean_lolo": calc_metrics(te_vals, [tr_mean] * len(te_vals)),
        }

    out = {
        "task": "6.5",
        "date": "2026-12-10",
        "gate4_status": "FAILED_DEFERRED",
        "ridge_status": "DEFERRED_GATE4_FAILED",
        "xgboost_status": "INELIGIBLE_NOT_ATTEMPTED_GATE4_FAILED",
        "publication_classification": "Experimental / Research Appendix (No numerical outlook published)",
        "non_overlapping_dataset": {
            "property_category": "Flat/Apartment",
            "windows_by_locality": windows_by_loc,
            "total_independent_windows": len(no_rows),
        },
        "chronological_non_overlapping_windows_2_and_3": {
            "train_window": "Window 1 (2022-Q1 -> 2023-Q1, n=5)",
            "test_windows": "Windows 2 & 3 (2023-Q1/Q2 & 2024-Q1/Q2 starts, n=10)",
            "train_mean_excess_pp": round(mean_train, 3),
            "benchmark_zero_baseline": calc_metrics(y_true_2, pred_zero_2),
            "naive_persistence_baseline": calc_metrics(y_true_2, pred_pers_2),
            "historical_mean_baseline": calc_metrics(y_true_2, pred_mean_2),
        },
        "chronological_strict_embargo_window_3_only": {
            "train_window": "Window 1 (2022-Q1 -> 2023-Q1, n=5)",
            "embargo": "Window 2 (>=4Q outcome gap)",
            "test_window": "Window 3 (2024-Q1/Q2 -> 2025-Q1/Q2, n=5)",
            "benchmark_zero_baseline": calc_metrics(y_true_emb, pred_zero_emb),
            "naive_persistence_baseline": calc_metrics(y_true_emb, pred_pers_emb),
            "historical_mean_baseline": calc_metrics(y_true_emb, pred_mean_emb),
        },
        "lolo_non_overlapping_all_15": {
            "benchmark_zero_baseline": calc_metrics(lolo_true, lolo_zero),
            "historical_mean_lolo": calc_metrics(lolo_true, lolo_mean),
            "by_locality": lolo_by_loc,
        },
    }
    with (PROCESSED_DIR / "task6_5_baseline_results.json").open("w") as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    print(json.dumps(run_baselines(), indent=2))
