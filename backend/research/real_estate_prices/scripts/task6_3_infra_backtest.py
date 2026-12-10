"""Task 6.3 — Pre-Registered Historical Infrastructure Exposure Backtest.

Internal Research Track (Track B) only.
Implements the pre-registered analysis plan in docs/phase6_infrastructure_backtest.md:
- Primary event: INFRA-04 (Namo Bharat RRTS Priority Section, operational 2023-10-20 / 2023-Q4)
- Exposed (<= 2.0 km): Vasundhara (0.910 km), Mohan Nagar (1.966 km)
- Comparison (> 3.0 km): Pratap Vihar (3.138 km), Indirapuram (3.300 km), Vaishali (3.979 km)
- Balanced complete-case sensitivity: Vasundhara vs Indirapuram + Vaishali
- Primary outcome: Excess QoQ Appreciation vs NHB RESIDEX Ghaziabad (HPI@Assessment)
- Mandatory checks: Pre-trend, Placebo (2022-Q4), Anticipation ([-2Q, -1Q]), INFRA-05 short-horizon, Pratap Vihar exploratory case.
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
REPO_ROOT = BASE_DIR.parents[2]
PROJECTS_CSV = REPO_ROOT / "backend" / "research" / "infrastructure" / "data" / "raw" / "official" / "projects_register.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
CHARTS_DIR = BASE_DIR / "docs" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

EXPOSED_LOCS = {"Vasundhara", "Mohan Nagar"}
COMPARISON_LOCS = {"Pratap Vihar", "Indirapuram", "Vaishali"}
BALANCED_COMPARISON = {"Indirapuram", "Vaishali"}


def q_to_idx(q: str) -> int:
    yr, qn = q.split("-Q")
    return int(yr) * 4 + (int(qn) - 1)


def mean(vals: list[float]) -> float | None:
    return round(sum(vals) / len(vals), 3) if vals else None


def linear_slope(xs: list[int], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return round(num / den, 4) if den > 0 else 0.0


def run_backtest() -> dict:
    # 1. Load official projects register
    with PROJECTS_CSV.open() as f:
        infra_csv = list(csv.DictReader(f))

    infra_inv_path = PROCESSED_DIR / "task6_3_infra_inventory.csv"
    with infra_inv_path.open("w", newline="") as f:
        fields = [
            "project_id", "project_name", "project_type", "project_status",
            "official_source", "source_url", "announcement_date", "construction_start_date",
            "expected_completion_date", "actual_completion_date", "eligible_for_2022_2026_backtest", "notes",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in infra_csv:
            elig = "primary_2023_Q4_operational" if r["project_id"] == "INFRA-04" else (
                "secondary_2026_Q1_operational" if r["project_id"] == "INFRA-05" else "excluded_pre_2022_or_proposed"
            )
            w.writerow({k: r.get(k, "") for k in fields if k != "eligible_for_2022_2026_backtest"} | {"eligible_for_2022_2026_backtest": elig})

    # 2. Load PostgreSQL data
    with SessionLocal() as db:
        impacts = db.execute(
            text(
                """
                SELECT p.project_code, p.status, l.id AS locality_id, l.name AS locality,
                       i.distance_km, i.impact_type
                FROM project_locality_impact i
                JOIN infrastructure_projects p ON p.id = i.project_id
                JOIN localities l ON l.id = i.locality_id
                ORDER BY p.project_code, l.name
                """
            )
        ).fetchall()

        ppo = db.execute(
            text(
                """
                SELECT p.locality_id, l.name AS locality, p.property_category, p.observation_quarter,
                       p.is_partial_period, p.price_per_sqft, p.area_basis, p.price_type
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

    # Write project-locality exposure table
    exp_path = PROCESSED_DIR / "task6_3_project_locality_exposure.csv"
    with exp_path.open("w", newline="") as f:
        fields = [
            "project_code", "project_status", "locality_id", "locality",
            "distance_km", "geographic_relationship", "infra04_exposure_group", "limitations",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in impacts:
            grp = "N/A"
            if r.project_code == "INFRA-04":
                grp = "exposed_le_2km" if r.locality in EXPOSED_LOCS else "comparison_gt_3km"
            w.writerow(
                {
                    "project_code": r.project_code,
                    "project_status": r.status,
                    "locality_id": str(r.locality_id),
                    "locality": r.locality,
                    "distance_km": float(r.distance_km) if r.distance_km is not None else "",
                    "geographic_relationship": "straight_line_corridor_proxy" if r.distance_km is not None else "corridor_proposed_unmeasured",
                    "infra04_exposure_group": grp,
                    "limitations": "Straight-line proxy distance; does not measure road travel time or direct station access",
                }
            )

    # 3. Compute NHB QoQ & Locality QoQ + ExcessQoQ
    nhb_vals = {r.observation_quarter: float(r.index_value) for r in nhb_rows if r.index_value is not None}
    nhb_qs = sorted(nhb_vals.keys(), key=q_to_idx)
    nhb_qoq = {}
    for i in range(1, len(nhb_qs)):
        q_cur, q_prev = nhb_qs[i], nhb_qs[i - 1]
        if q_to_idx(q_cur) - q_to_idx(q_prev) == 1:
            nhb_qoq[q_cur] = ((nhb_vals[q_cur] / nhb_vals[q_prev]) - 1.0) * 100.0

    # Organize prices by (locality, category) -> {q: price}
    prices = defaultdict(dict)
    loc_ids = {}
    for r in ppo:
        prices[(r.locality, r.property_category)][r.observation_quarter] = float(r.price_per_sqft)
        loc_ids[r.locality] = str(r.locality_id)

    all_complete_qs = sorted({r.observation_quarter for r in ppo}, key=q_to_idx)
    infra04_q = "2023-Q4"
    infra04_idx = q_to_idx(infra04_q)

    backtest_rows = []
    for (loc, cat), q_map in sorted(prices.items()):
        if loc == "Mohan Nagar" and cat == "Builder Floor":
            continue  # Pre-registered exclusion (2/19 obs)
        exp_group = "exposed" if loc in EXPOSED_LOCS else "comparison"
        for i in range(1, len(all_complete_qs)):
            q_cur = all_complete_qs[i]
            q_prev = all_complete_qs[i - 1]
            if q_cur not in q_map or q_prev not in q_map:
                continue
            qoq = ((q_map[q_cur] / q_map[q_prev]) - 1.0) * 100.0
            bench_qoq = nhb_qoq.get(q_cur)
            excess_qoq = (qoq - bench_qoq) if bench_qoq is not None else None
            rel_t = q_to_idx(q_cur) - infra04_idx
            stage = "pre_operational" if rel_t < 0 else ("operational_quarter" if rel_t == 0 else "post_operational")
            backtest_rows.append(
                {
                    "locality_id": loc_ids[loc],
                    "locality": loc,
                    "property_category": cat,
                    "quarter": q_cur,
                    "rel_quarter_infra04": rel_t,
                    "exposure_group": exp_group,
                    "is_balanced_sample": loc in ({"Vasundhara"} | BALANCED_COMPARISON),
                    "price_per_sqft": q_map[q_cur],
                    "qoq_pct": round(qoq, 3),
                    "nhb_assessment_qoq_pct": round(bench_qoq, 3) if bench_qoq is not None else "",
                    "excess_qoq_pp": round(excess_qoq, 3) if excess_qoq is not None else "",
                    "infra04_stage": stage,
                }
            )

    bt_path = PROCESSED_DIR / "task6_3_backtest_dataset.csv"
    with bt_path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(backtest_rows[0].keys()))
        w.writeheader()
        w.writerows(backtest_rows)

    # 4. Run Pre-Registered Statistical Checks (Flat/Apartment Primary + Balanced Sensitivity)
    def eval_did(cat: str, balanced_only: bool, metric_key: str, pre_range: tuple[int, int], post_range: tuple[int, int]) -> dict:
        sub = [
            r for r in backtest_rows
            if r["property_category"] == cat
            and (not balanced_only or r["is_balanced_sample"])
            and isinstance(r[metric_key], (int, float))
        ]
        exp_pre = [r[metric_key] for r in sub if r["exposure_group"] == "exposed" and pre_range[0] <= r["rel_quarter_infra04"] <= pre_range[1]]
        cmp_pre = [r[metric_key] for r in sub if r["exposure_group"] == "comparison" and pre_range[0] <= r["rel_quarter_infra04"] <= pre_range[1]]
        exp_post = [r[metric_key] for r in sub if r["exposure_group"] == "exposed" and post_range[0] <= r["rel_quarter_infra04"] <= post_range[1]]
        cmp_post = [r[metric_key] for r in sub if r["exposure_group"] == "comparison" and post_range[0] <= r["rel_quarter_infra04"] <= post_range[1]]

        m_ep, m_cp = mean(exp_pre), mean(cmp_pre)
        m_eo, m_co = mean(exp_post), mean(cmp_post)
        did = round((m_eo - m_ep) - (m_co - m_cp), 3) if None not in (m_ep, m_cp, m_eo, m_co) else None
        return {
            "n_exposed_pre": len(exp_pre),
            "n_comparison_pre": len(cmp_pre),
            "n_exposed_post": len(exp_post),
            "n_comparison_post": len(cmp_post),
            "exposed_pre_mean": m_ep,
            "comparison_pre_mean": m_cp,
            "pre_diff_exposed_minus_comp": round(m_ep - m_cp, 3) if None not in (m_ep, m_cp) else None,
            "exposed_post_mean": m_eo,
            "comparison_post_mean": m_co,
            "post_diff_exposed_minus_comp": round(m_eo - m_co, 3) if None not in (m_eo, m_co) else None,
            "did_estimate_pp": did,
        }

    # Pre-trend slopes [-6Q, -2Q]
    def pre_trend_check(cat: str, balanced_only: bool) -> dict:
        sub = [
            r for r in backtest_rows
            if r["property_category"] == cat
            and (not balanced_only or r["is_balanced_sample"])
            and isinstance(r["excess_qoq_pp"], (int, float))
            and -6 <= r["rel_quarter_infra04"] <= -2
        ]
        exp_pts = [(r["rel_quarter_infra04"], r["excess_qoq_pp"]) for r in sub if r["exposure_group"] == "exposed"]
        cmp_pts = [(r["rel_quarter_infra04"], r["excess_qoq_pp"]) for r in sub if r["exposure_group"] == "comparison"]
        return {
            "window": "[-6Q, -2Q] (2022-Q2 to 2023-Q2)",
            "exposed_mean_excess_qoq": mean([y for _, y in exp_pts]),
            "comparison_mean_excess_qoq": mean([y for _, y in cmp_pts]),
            "exposed_slope_per_q": linear_slope([x for x, _ in exp_pts], [y for _, y in exp_pts]),
            "comparison_slope_per_q": linear_slope([x for x, _ in cmp_pts], [y for _, y in cmp_pts]),
        }

    # Placebo check: Fake event at 2022-Q4 (rel_t = -4) inside pre-event [2022-Q2..2023-Q3] = [-6..-1]
    # Pre-placebo: [-6, -5] (2022-Q2..2022-Q3), Post-placebo: [-3, -1] (2023-Q1..2023-Q3)
    placebo_flat_all = eval_did("Flat/Apartment", False, "excess_qoq_pp", (-6, -5), (-3, -1))
    placebo_flat_bal = eval_did("Flat/Apartment", True, "excess_qoq_pp", (-6, -5), (-3, -1))

    # Anticipation check: [-6, -3] vs [-2, -1]
    anticipation_flat_all = eval_did("Flat/Apartment", False, "excess_qoq_pp", (-6, -3), (-2, -1))
    anticipation_flat_bal = eval_did("Flat/Apartment", True, "excess_qoq_pp", (-6, -3), (-2, -1))

    # Secondary INFRA-05 (2026-Q1 operational): post = 2026-Q2..2026-Q3 (raw QoQ)
    infra05_check = {}
    for cat in ["Flat/Apartment", "Builder Floor"]:
        exp_26 = [r["qoq_pct"] for r in backtest_rows if r["property_category"] == cat and r["exposure_group"] == "exposed" and r["quarter"] in {"2026-Q2", "2026-Q3"}]
        cmp_26 = [r["qoq_pct"] for r in backtest_rows if r["property_category"] == cat and r["exposure_group"] == "comparison" and r["quarter"] in {"2026-Q2", "2026-Q3"}]
        infra05_check[cat] = {
            "exposed_2026q2_q3_mean_qoq": mean(exp_26),
            "comparison_2026q2_q3_mean_qoq": mean(cmp_26),
            "diff_pp": round(mean(exp_26) - mean(cmp_26), 3) if exp_26 and cmp_26 else None,
        }

    # Pratap Vihar exploratory summary
    pv_flat = [r for r in backtest_rows if r["locality"] == "Pratap Vihar" and r["property_category"] == "Flat/Apartment"]
    pv_bf = [r for r in backtest_rows if r["locality"] == "Pratap Vihar" and r["property_category"] == "Builder Floor"]

    results = {
        "pre_registration_date": "2026-12-10",
        "primary_event": "INFRA-04 (Namo Bharat RRTS Priority Section, 2023-10-20 / 2023-Q4)",
        "pre_trend_flat_all": pre_trend_check("Flat/Apartment", False),
        "pre_trend_flat_balanced": pre_trend_check("Flat/Apartment", True),
        "did_flat_all_post_1_4q": eval_did("Flat/Apartment", False, "excess_qoq_pp", (-6, -1), (1, 4)),
        "did_flat_all_post_1_8q": eval_did("Flat/Apartment", False, "excess_qoq_pp", (-6, -1), (1, 8)),
        "did_flat_balanced_post_1_4q": eval_did("Flat/Apartment", True, "excess_qoq_pp", (-6, -1), (1, 4)),
        "did_flat_balanced_post_1_8q": eval_did("Flat/Apartment", True, "excess_qoq_pp", (-6, -1), (1, 8)),
        "did_bf_balanced_post_1_4q": eval_did("Builder Floor", True, "excess_qoq_pp", (-6, -1), (1, 4)),
        "did_bf_balanced_post_1_8q": eval_did("Builder Floor", True, "excess_qoq_pp", (-6, -1), (1, 8)),
        "anticipation_flat_all": anticipation_flat_all,
        "anticipation_flat_balanced": anticipation_flat_bal,
        "placebo_2022q4_flat_all": placebo_flat_all,
        "placebo_2022q4_flat_balanced": placebo_flat_bal,
        "infra05_2026q1_short_horizon_raw_qoq": infra05_check,
        "pratap_vihar_exploratory": {
            "flat_n_qoq": len(pv_flat),
            "flat_mean_qoq": mean([r["qoq_pct"] for r in pv_flat]),
            "flat_mean_excess_qoq": mean([r["excess_qoq_pp"] for r in pv_flat if isinstance(r["excess_qoq_pp"], (int, float))]),
            "bf_n_qoq": len(pv_bf),
            "bf_mean_qoq": mean([r["qoq_pct"] for r in pv_bf]),
            "note": "Exploratory/anecdotal only; INFRA-07 (0.399 km) became operational 2021-04-01 before 2022-Q1 price series.",
        },
    }

    with (PROCESSED_DIR / "task6_3_backtest_results.json").open("w") as f:
        json.dump(results, f, indent=2)

    _plot_event_study(backtest_rows, CHARTS_DIR / "task6_3_rrts_event_study.svg")
    return results


def _plot_event_study(backtest_rows: list[dict], out_path: Path) -> None:
    sub = [
        r for r in backtest_rows
        if r["property_category"] == "Flat/Apartment" and isinstance(r["excess_qoq_pp"], (int, float))
    ]
    rel_ts = sorted({r["rel_quarter_infra04"] for r in sub})
    exp_means = []
    cmp_means = []
    for t in rel_ts:
        ev = [r["excess_qoq_pp"] for r in sub if r["rel_quarter_infra04"] == t and r["exposure_group"] == "exposed"]
        cv = [r["excess_qoq_pp"] for r in sub if r["rel_quarter_infra04"] == t and r["exposure_group"] == "comparison"]
        exp_means.append((t, mean(ev)))
        cmp_means.append((t, mean(cv)))

    all_v = [v for _, v in exp_means + cmp_means if v is not None]
    ymin = math.floor(min(all_v) / 2.0) * 2.0
    ymax = math.ceil(max(all_v) / 2.0) * 2.0
    w, h = 900, 420
    ml, mr, mt, mb = 70, 210, 48, 60
    pw, ph = w - ml - mr, h - mt - mb

    def x_pos(t: int) -> float:
        return ml + ((t - rel_ts[0]) / max(rel_ts[-1] - rel_ts[0], 1)) * pw

    def y_pos(v: float) -> float:
        return mt + ph - ((v - ymin) / max(ymax - ymin, 1.0)) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="font-family:Arial,sans-serif;background:#fff">',
        f'<text x="{ml}" y="26" font-size="14" font-weight="bold" fill="#111">INFRA-04 Event Study: Excess QoQ Appreciation vs NHB RESIDEX (Flat/Apartment)</text>',
    ]
    # Zero line & event line
    if ymin <= 0 <= ymax:
        y0 = y_pos(0.0)
        lines.append(f'<line x1="{ml}" y1="{y0:.1f}" x2="{ml+pw}" y2="{y0:.1f}" stroke="#9ca3af" stroke-dasharray="4,4"/>')
    x_ev = x_pos(0)
    lines.append(f'<line x1="{x_ev:.1f}" y1="{mt}" x2="{x_ev:.1f}" y2="{mt+ph}" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="4,3"/>')
    lines.append(f'<text x="{x_ev+4:.1f}" y="{mt+14}" font-size="10" fill="#dc2626">2023-Q4 Operational</text>')

    for step in range(5):
        v = ymin + (ymax - ymin) * (step / 4.0)
        yp = y_pos(v)
        lines.append(f'<line x1="{ml}" y1="{yp:.1f}" x2="{ml+pw}" y2="{yp:.1f}" stroke="#e5e7eb"/>')
        lines.append(f'<text x="{ml-8}" y="{yp+4:.1f}" font-size="10" text-anchor="end" fill="#444">{v:.1f} pp</text>')

    for t in rel_ts:
        xp = x_pos(t)
        lines.append(f'<text x="{xp:.1f}" y="{mt+ph+18}" font-size="9" text-anchor="middle" fill="#444">{t:+d}Q</text>')

    lines.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#999"/>')
    for lbl, pts, color in [
        ("Exposed (<=2km: Vasundhara, Mohan Nagar)", exp_means, "#1f77b4"),
        ("Comparison (>3km: Indirapuram, Vaishali, Pratap Vihar)", cmp_means, "#ff7f0e"),
    ]:
        valid_pts = [(x_pos(t), y_pos(v)) for t, v in pts if v is not None]
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in valid_pts)
        lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.2" points="{pts_str}"/>')
        for x, y in valid_pts:
            lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{color}"/>')

    lines.append(f'<line x1="{ml+pw+12}" y1="{mt+24}" x2="{ml+pw+32}" y2="{mt+24}" stroke="#1f77b4" stroke-width="2.5"/>')
    lines.append(f'<text x="{ml+pw+38}" y="{mt+28}" font-size="10" fill="#222">Exposed (&lt;=2 km)</text>')
    lines.append(f'<line x1="{ml+pw+12}" y1="{mt+48}" x2="{ml+pw+32}" y2="{mt+48}" stroke="#ff7f0e" stroke-width="2.5"/>')
    lines.append(f'<text x="{ml+pw+38}" y="{mt+52}" font-size="10" fill="#222">Comparison (&gt;3 km)</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines))


if __name__ == "__main__":
    res = run_backtest()
    print(json.dumps(res, indent=2))
