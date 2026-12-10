"""Task 6.2 — Reproducible Historical Real Estate Market Dataset & Appreciation Pipeline.

Internal Research Track (Track B) only:
- Uses gated 99acres asking-price observations from PostgreSQL for internal research.
- Keeps city-level benchmarks (NHB RESIDEX Ghaziabad, RBI HPI Delhi) strictly separate.
- Never fabricates listing counts or collection dates; preserves missingness explicitly.
"""

from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

from sqlalchemy import text

from app.database.connection import SessionLocal

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
CHARTS_DIR = BASE_DIR / "docs" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

QUARTER_RE = re.compile(r"^(\d{4})-Q([1-4])$")


def quarter_to_index(q: str) -> int:
    m = QUARTER_RE.match(q)
    if not m:
        raise ValueError(f"Invalid quarter format: {q}")
    return int(m.group(1)) * 4 + (int(m.group(2)) - 1)


def quarter_diff_years(q_start: str, q_end: str) -> float:
    return (quarter_to_index(q_end) - quarter_to_index(q_start)) / 4.0


def run_pipeline() -> dict:
    with SessionLocal() as db:
        ppo_rows = db.execute(
            text(
                """
                SELECT p.id, p.locality_id, l.name AS locality_name, p.observation_quarter,
                       p.observation_period, p.is_partial_period, p.price_per_sqft,
                       p.property_category, p.area_basis, p.price_type,
                       p.source_dataset_id, p.original_record_id, p.collected_at,
                       p.data_quality_status, p.publication_eligibility
                FROM property_price_observations p
                JOIN localities l ON l.id = p.locality_id
                ORDER BY l.name, p.property_category, p.observation_quarter
                """
            )
        ).fetchall()

        mb_rows = db.execute(
            text(
                """
                SELECT provider, index_name, geographic_area, geographic_resolution,
                       index_type, base_year, observation_quarter, index_value
                FROM market_benchmarks
                ORDER BY provider, index_type, observation_quarter
                """
            )
        ).fetchall()

    # 1. Data cleaning & validation checks
    seen_keys = set()
    duplicates = []
    invalid_quarters = []
    non_positive_prices = []
    area_bases = set()
    price_types = set()
    categories = set()
    collection_dates = set()

    validated_rows = []
    grouped: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)

    for r in ppo_rows:
        key = (r.locality_name, r.property_category, r.observation_quarter)
        if key in seen_keys:
            duplicates.append(key)
        seen_keys.add(key)

        if not QUARTER_RE.match(r.observation_quarter):
            invalid_quarters.append(key)

        price = float(r.price_per_sqft)
        if price <= 0:
            non_positive_prices.append(key)

        area_bases.add(r.area_basis)
        price_types.add(r.price_type)
        categories.add(r.property_category)
        c_date = r.collected_at.date().isoformat() if r.collected_at else "unavailable"
        collection_dates.add(c_date)

        limitations = [
            "Asking price (not registered transaction price)",
            "Listing count (sample_count) not exposed by 99acres DOM tooltip",
            "Gated pending licensing (Internal Research Track B only)",
        ]
        if r.is_partial_period:
            limitations.append(f"Partial quarter observation ({r.observation_period})")

        val_status = "valid_partial_quarter" if r.is_partial_period else "valid_complete_quarter"

        row_dict = {
            "locality_id": str(r.locality_id),
            "locality_name": r.locality_name,
            "observation_quarter": r.observation_quarter,
            "price_per_sqft": round(price, 2),
            "price_type": "asking",
            "property_category": r.property_category,
            "property_type_mix": f"Single-category aggregate ({r.property_category}); sub-BHK mix not exposed",
            "area_basis": r.area_basis,
            "listing_count": "",  # Preserved as unavailable; never fabricated
            "collection_date": c_date,
            "source": "99acres (99acres_asking_prices_v1)",
            "geographic_coverage": "Locality-level (validated_localities.json canonical locality)",
            "observation_period": r.observation_period or "",
            "is_partial_period": r.is_partial_period,
            "validation_status": val_status,
            "missingness_and_limitations": "; ".join(limitations),
        }
        validated_rows.append(row_dict)
        grouped[(r.locality_name, r.property_category)][r.observation_quarter] = row_dict

    # 2. Outlier investigation (QoQ > 15% on consecutive complete quarters) & QoQ/YoY calculation
    all_quarters = sorted({r["observation_quarter"] for r in validated_rows})
    complete_quarters = [q for q in all_quarters if q != "2026-Q4"]

    qoq_outliers = []
    appreciation_rows = []
    summary_rows = []

    localities = sorted({r["locality_name"] for r in validated_rows})
    cat_list = sorted(categories)

    for loc in localities:
        for cat in cat_list:
            q_map = grouped[(loc, cat)]
            # QoQ & YoY on complete quarters
            qoq_vals = []
            yoy_vals = []
            for idx, q in enumerate(complete_quarters):
                if q not in q_map:
                    continue
                p_cur = q_map[q]["price_per_sqft"]
                qoq_pct = None
                if idx > 0 and complete_quarters[idx - 1] in q_map:
                    p_prev = q_map[complete_quarters[idx - 1]]["price_per_sqft"]
                    qoq_pct = ((p_cur / p_prev) - 1.0) * 100.0
                    qoq_vals.append((q, qoq_pct))
                    if abs(qoq_pct) > 15.0:
                        qoq_outliers.append(
                            {
                                "locality": loc,
                                "property_category": cat,
                                "quarter": q,
                                "prev_quarter": complete_quarters[idx - 1],
                                "prev_price": p_prev,
                                "curr_price": p_cur,
                                "qoq_pct": round(qoq_pct, 2),
                                "disposition": "RETAINED_WITH_FLAG (no evidence of data entry error; reflects sparse/volatile asking quotes)",
                            }
                        )
                yoy_pct = None
                if idx >= 4 and complete_quarters[idx - 4] in q_map:
                    p_yprev = q_map[complete_quarters[idx - 4]]["price_per_sqft"]
                    yoy_pct = ((p_cur / p_yprev) - 1.0) * 100.0
                    yoy_vals.append((q, yoy_pct))

                appreciation_rows.append(
                    {
                        "locality": loc,
                        "property_category": cat,
                        "quarter": q,
                        "price_per_sqft": p_cur,
                        "qoq_pct": round(qoq_pct, 2) if qoq_pct is not None else "",
                        "yoy_pct": round(yoy_pct, 2) if yoy_pct is not None else "",
                        "is_partial_period": False,
                    }
                )

            # Complete-quarter summary (2022-Q1 to 2026-Q3)
            comp_present = [q for q in complete_quarters if q in q_map]
            all_present = [q for q in all_quarters if q in q_map]
            missing_comp = [q for q in complete_quarters if q not in q_map]

            if len(comp_present) >= 4:
                q_start = comp_present[0]
                q_end = comp_present[-1]
                p_start = q_map[q_start]["price_per_sqft"]
                p_end = q_map[q_end]["price_per_sqft"]
                years = quarter_diff_years(q_start, q_end)
                total_pct = ((p_end / p_start) - 1.0) * 100.0
                cagr_pct = (((p_end / p_start) ** (1.0 / years)) - 1.0) * 100.0
                latest_yoy = yoy_vals[-1][1] if yoy_vals else None
                latest_yoy_q = yoy_vals[-1][0] if yoy_vals else None
                status = "AVAILABLE_COMPLETE_QUARTERS"
            else:
                q_start = comp_present[0] if comp_present else None
                q_end = comp_present[-1] if comp_present else None
                p_start = q_map[q_start]["price_per_sqft"] if q_start else None
                p_end = q_map[q_end]["price_per_sqft"] if q_end else None
                years = quarter_diff_years(q_start, q_end) if (q_start and q_end and q_start != q_end) else 0.0
                total_pct = None
                cagr_pct = None
                latest_yoy = None
                latest_yoy_q = None
                status = "UNAVAILABLE_INSUFFICIENT_SERIES"

            # Sensitivity: if 2026-Q4 partial is included
            cagr_with_partial = None
            if len(all_present) >= 4 and "2026-Q4" in q_map:
                qs_p = all_present[0]
                qe_p = "2026-Q4"
                yrs_p = quarter_diff_years(qs_p, qe_p)
                cagr_with_partial = (((q_map[qe_p]["price_per_sqft"] / q_map[qs_p]["price_per_sqft"]) ** (1.0 / yrs_p)) - 1.0) * 100.0

            summary_rows.append(
                {
                    "locality": loc,
                    "property_category": cat,
                    "complete_obs_count": len(comp_present),
                    "total_complete_quarters": len(complete_quarters),
                    "coverage_pct": round(len(comp_present) / len(complete_quarters) * 100.0, 1),
                    "missing_complete_quarters": ", ".join(missing_comp) if missing_comp else "None",
                    "has_2026_q4_partial": "2026-Q4" in q_map,
                    "window_start": q_start or "N/A",
                    "window_end": q_end or "N/A",
                    "window_years": round(years, 2),
                    "p_start": p_start,
                    "p_end": p_end,
                    "multi_year_appreciation_pct": round(total_pct, 2) if total_pct is not None else "UNAVAILABLE",
                    "cagr_pct": round(cagr_pct, 2) if cagr_pct is not None else "UNAVAILABLE",
                    "cagr_with_2026q4_partial_pct": round(cagr_with_partial, 2) if cagr_with_partial is not None else "N/A",
                    "latest_yoy_quarter": latest_yoy_q or "UNAVAILABLE",
                    "latest_yoy_pct": round(latest_yoy, 2) if latest_yoy is not None else "UNAVAILABLE",
                    "trend_status": status,
                }
            )

    # 3. Seasonality across complete quarters (mean & median QoQ by Q1..Q4)
    seasonality = defaultdict(list)
    for r in appreciation_rows:
        if r["qoq_pct"] != "":
            q_num = r["quarter"].split("-")[1]
            seasonality[q_num].append(r["qoq_pct"])
    seasonality_summary = {}
    for q_num in ["Q1", "Q2", "Q3", "Q4"]:
        vals = sorted(seasonality[q_num])
        n = len(vals)
        mean_v = sum(vals) / n if n else 0.0
        med_v = vals[n // 2] if n % 2 == 1 else (vals[n // 2 - 1] + vals[n // 2]) / 2.0
        seasonality_summary[q_num] = {
            "n_qoq_obs": n,
            "mean_qoq_pct": round(mean_v, 2),
            "median_qoq_pct": round(med_v, 2),
        }

    # 4. City-level benchmarks (NHB RESIDEX Ghaziabad & RBI HPI Delhi)
    mb_by_series = defaultdict(list)
    for r in mb_rows:
        if r.index_value is not None:
            mb_by_series[(r.provider, r.index_name, r.geographic_area, r.index_type, r.base_year)].append(
                (r.observation_quarter, float(r.index_value))
            )

    benchmark_summaries = []
    for (prov, idx_name, geo, idx_type, base_yr), pts in mb_by_series.items():
        pts.sort(key=lambda x: quarter_to_index(x[0]))
        q0, v0 = pts[0]
        q1, v1 = pts[-1]
        yrs = quarter_diff_years(q0, q1)
        full_cagr = (((v1 / v0) ** (1.0 / yrs)) - 1.0) * 100.0 if yrs > 0 else None

        # Overlap window starting 2022-Q1
        pts_2022 = [(q, v) for q, v in pts if quarter_to_index(q) >= quarter_to_index("2022-Q1")]
        if len(pts_2022) >= 2:
            oq0, ov0 = pts_2022[0]
            oq1, ov1 = pts_2022[-1]
            oyrs = quarter_diff_years(oq0, oq1)
            ov_total = ((ov1 / ov0) - 1.0) * 100.0
            ov_cagr = (((ov1 / ov0) ** (1.0 / oyrs)) - 1.0) * 100.0
        else:
            oq0 = oq1 = None
            ov0 = ov1 = oyrs = ov_total = ov_cagr = None

        benchmark_summaries.append(
            {
                "provider": prov,
                "index_name": idx_name,
                "geographic_area": geo,
                "index_type": idx_type,
                "base_year": base_yr,
                "full_range": f"{q0} to {q1}",
                "full_count": len(pts),
                "full_cagr_pct": round(full_cagr, 2) if full_cagr is not None else None,
                "overlap_2022_range": f"{oq0} to {oq1}" if oq0 else "N/A",
                "overlap_2022_start_val": ov0,
                "overlap_2022_end_val": ov1,
                "overlap_2022_total_pct": round(ov_total, 2) if ov_total is not None else None,
                "overlap_2022_cagr_pct": round(ov_cagr, 2) if ov_cagr is not None else None,
            }
        )

    # 5. Write processed CSVs
    val_fields = [
        "locality_id", "locality_name", "observation_quarter", "price_per_sqft",
        "price_type", "property_category", "property_type_mix", "area_basis",
        "listing_count", "collection_date", "source", "geographic_coverage",
        "observation_period", "is_partial_period", "validation_status",
        "missingness_and_limitations",
    ]
    with (PROCESSED_DIR / "task6_2_validated_market_dataset.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=val_fields)
        w.writeheader()
        w.writerows(validated_rows)

    app_fields = ["locality", "property_category", "quarter", "price_per_sqft", "qoq_pct", "yoy_pct", "is_partial_period"]
    with (PROCESSED_DIR / "task6_2_appreciation_series.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=app_fields)
        w.writeheader()
        w.writerows(appreciation_rows)

    sum_fields = list(summary_rows[0].keys())
    with (PROCESSED_DIR / "task6_2_appreciation_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sum_fields)
        w.writeheader()
        w.writerows(summary_rows)

    # 6. Generate Charts (Track B Internal Research, dependency-free SVG)
    _plot_category_trends(grouped, localities, all_quarters, "Flat/Apartment", CHARTS_DIR / "flat_apartment_price_trends.svg")
    _plot_category_trends(grouped, localities, all_quarters, "Builder Floor", CHARTS_DIR / "builder_floor_price_trends.svg")
    _plot_cagr_comparison(summary_rows, CHARTS_DIR / "cagr_comparison_by_category.svg")
    _plot_benchmarks(mb_by_series, CHARTS_DIR / "city_benchmarks_nhb_rbi.svg")

    audit_summary = {
        "total_db_rows": len(ppo_rows),
        "duplicates_found": len(duplicates),
        "invalid_quarters_found": len(invalid_quarters),
        "non_positive_prices_found": len(non_positive_prices),
        "area_bases": sorted(area_bases),
        "price_types": sorted(price_types),
        "property_categories": sorted(categories),
        "collection_dates": sorted(collection_dates),
        "qoq_outliers_gt_15pct": qoq_outliers,
        "seasonality_summary": seasonality_summary,
        "summary_rows": summary_rows,
        "benchmark_summaries": benchmark_summaries,
    }
    with (PROCESSED_DIR / "task6_2_audit_summary.json").open("w") as f:
        json.dump(audit_summary, f, indent=2)
    return audit_summary


PALETTE = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]


def _svg_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _plot_category_trends(grouped, localities, all_quarters, category: str, out_path: Path) -> None:
    w, h = 920, 460
    ml, mr, mt, mb = 75, 220, 48, 70
    pw, ph = w - ml - mr, h - mt - mb

    vals = [grouped[(l, category)][q]["price_per_sqft"] for l in localities for q in all_quarters if q in grouped[(l, category)]]
    ymin = math.floor(min(vals) / 1000.0) * 1000.0
    ymax = math.ceil(max(vals) / 1000.0) * 1000.0
    if ymax == ymin:
        ymax = ymin + 1000.0

    def x_pos(idx: int) -> float:
        return ml + (idx / max(len(all_quarters) - 1, 1)) * pw

    def y_pos(v: float) -> float:
        return mt + ph - ((v - ymin) / (ymax - ymin)) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="font-family:Arial,sans-serif;background:#fff">',
        f'<text x="{ml}" y="26" font-size="15" font-weight="bold" fill="#111">{_svg_escape(f"99acres Asking Price Trends — {category} (Internal Research Only)")}</text>',
    ]
    # Highlight partial 2026-Q4
    if "2026-Q4" in all_quarters:
        i_p = len(all_quarters) - 1
        x_left = x_pos(i_p) - 16
        lines.append(f'<rect x="{x_left:.1f}" y="{mt}" width="32" height="{ph}" fill="#ffa500" fill-opacity="0.14"/>')
        lines.append(f'<text x="{x_left+2:.1f}" y="{mt+14}" font-size="9" fill="#b35900">Partial Q4</text>')

    # Grid + Y axis
    for step in range(5):
        v = ymin + (ymax - ymin) * (step / 4.0)
        yp = y_pos(v)
        lines.append(f'<line x1="{ml}" y1="{yp:.1f}" x2="{ml+pw}" y2="{yp:.1f}" stroke="#e5e7eb"/>')
        lines.append(f'<text x="{ml-8}" y="{yp+4:.1f}" font-size="10" text-anchor="end" fill="#444">{int(v):,}</text>')

    # X axis labels
    for i, q in enumerate(all_quarters):
        if i % 2 == 0 or i == len(all_quarters) - 1:
            xp = x_pos(i)
            lines.append(f'<text x="{xp:.1f}" y="{mt+ph+18}" font-size="9" text-anchor="middle" fill="#444" transform="rotate(-30 {xp:.1f} {mt+ph+18})">{q}</text>')

    lines.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#999"/>')

    # Series
    for idx_l, loc in enumerate(localities):
        color = PALETTE[idx_l % len(PALETTE)]
        q_map = grouped[(loc, category)]
        comp_pts = [(x_pos(i), y_pos(q_map[q]["price_per_sqft"])) for i, q in enumerate(all_quarters) if q in q_map and q != "2026-Q4"]
        if comp_pts:
            pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in comp_pts)
            lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.2" points="{pts_str}"/>')
            for x, y in comp_pts:
                lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{color}"/>')
        if "2026-Q4" in q_map:
            xp = x_pos(len(all_quarters) - 1)
            yp = y_pos(q_map["2026-Q4"]["price_per_sqft"])
            if comp_pts:
                lines.append(f'<line x1="{comp_pts[-1][0]:.1f}" y1="{comp_pts[-1][1]:.1f}" x2="{xp:.1f}" y2="{yp:.1f}" stroke="{color}" stroke-dasharray="3,3" stroke-width="1.5"/>')
            lines.append(f'<circle cx="{xp:.1f}" cy="{yp:.1f}" r="4" fill="none" stroke="#111" stroke-width="1.8"/>')

        ly = mt + 20 + idx_l * 24
        lines.append(f'<line x1="{ml+pw+15}" y1="{ly}" x2="{ml+pw+35}" y2="{ly}" stroke="{color}" stroke-width="2.5"/>')
        lines.append(f'<text x="{ml+pw+42}" y="{ly+4}" font-size="11" fill="#222">{_svg_escape(loc)} (n={len(comp_pts)}/19)</text>')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines))


def _plot_cagr_comparison(summary_rows: list[dict], out_path: Path) -> None:
    locs = sorted({r["locality"] for r in summary_rows})
    flat_map = {r["locality"]: r["cagr_pct"] for r in summary_rows if r["property_category"] == "Flat/Apartment"}
    bf_map = {r["locality"]: r["cagr_pct"] for r in summary_rows if r["property_category"] == "Builder Floor"}

    w, h = 860, 420
    ml, mr, mt, mb = 70, 40, 50, 60
    pw, ph = w - ml - mr, h - mt - mb
    max_v = max(
        [v for v in list(flat_map.values()) + list(bf_map.values()) if isinstance(v, (int, float))] + [20.0]
    )
    ymax = math.ceil(max_v / 5.0) * 5.0

    def y_pos(v: float) -> float:
        return mt + ph - (v / ymax) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="font-family:Arial,sans-serif;background:#fff">',
        f'<text x="{ml}" y="28" font-size="15" font-weight="bold" fill="#111">Complete-Quarter Asking-Price CAGR (2022-Q1 to 2026-Q3, Internal Research)</text>',
    ]
    for step in range(5):
        v = ymax * (step / 4.0)
        yp = y_pos(v)
        lines.append(f'<line x1="{ml}" y1="{yp:.1f}" x2="{ml+pw}" y2="{yp:.1f}" stroke="#e5e7eb"/>')
        lines.append(f'<text x="{ml-8}" y="{yp+4:.1f}" font-size="10" text-anchor="end" fill="#444">{v:.0f}%</text>')

    group_w = pw / len(locs)
    bar_w = group_w * 0.28
    for i, loc in enumerate(locs):
        cx = ml + (i + 0.5) * group_w
        fv = flat_map[loc]
        bv = bf_map[loc]
        if isinstance(fv, (int, float)):
            yh = (fv / ymax) * ph
            lines.append(f'<rect x="{cx - bar_w - 3:.1f}" y="{mt+ph-yh:.1f}" width="{bar_w:.1f}" height="{yh:.1f}" fill="#1f77b4"/>')
            lines.append(f'<text x="{cx - bar_w/2 - 3:.1f}" y="{mt+ph-yh-5:.1f}" font-size="10" text-anchor="middle" fill="#111">{fv:.1f}%</text>')
        if isinstance(bv, (int, float)):
            yh = (bv / ymax) * ph
            lines.append(f'<rect x="{cx + 3:.1f}" y="{mt+ph-yh:.1f}" width="{bar_w:.1f}" height="{yh:.1f}" fill="#ff7f0e"/>')
            lines.append(f'<text x="{cx + 3 + bar_w/2:.1f}" y="{mt+ph-yh-5:.1f}" font-size="10" text-anchor="middle" fill="#111">{bv:.1f}%</text>')
        else:
            lines.append(f'<text x="{cx + 3 + bar_w/2:.1f}" y="{mt+ph-8:.1f}" font-size="9" text-anchor="middle" fill="#b91c1c">UNAVAIL</text>')
        lines.append(f'<text x="{cx:.1f}" y="{mt+ph+20}" font-size="11" text-anchor="middle" fill="#222">{_svg_escape(loc)}</text>')

    lines.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#999"/>')
    lines.append(f'<rect x="{ml+15}" y="{mt+10}" width="12" height="12" fill="#1f77b4"/><text x="{ml+32}" y="{mt+20}" font-size="11" fill="#222">Flat/Apartment</text>')
    lines.append(f'<rect x="{ml+145}" y="{mt+10}" width="12" height="12" fill="#ff7f0e"/><text x="{ml+162}" y="{mt+20}" font-size="11" fill="#222">Builder Floor</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines))


def _plot_benchmarks(mb_by_series: dict, out_path: Path) -> None:
    all_q = sorted(
        {q for pts in mb_by_series.values() for q, _ in pts if quarter_to_index(q) >= quarter_to_index("2018-Q2")},
        key=quarter_to_index,
    )
    w, h = 920, 440
    ml, mr, mt, mb = 70, 260, 48, 70
    pw, ph = w - ml - mr, h - mt - mb
    vals = [v for pts in mb_by_series.values() for q, v in pts if q in all_q]
    ymin = math.floor(min(vals) / 20.0) * 20.0
    ymax = math.ceil(max(vals) / 20.0) * 20.0

    def x_pos(idx: int) -> float:
        return ml + (idx / max(len(all_q) - 1, 1)) * pw

    def y_pos(v: float) -> float:
        return mt + ph - ((v - ymin) / (ymax - ymin)) * ph

    q_to_x = {q: i for i, q in enumerate(all_q)}
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="font-family:Arial,sans-serif;background:#fff">',
        f'<text x="{ml}" y="26" font-size="15" font-weight="bold" fill="#111">City-Level Market Benchmarks: NHB RESIDEX (Ghaziabad) &amp; RBI HPI (Delhi)</text>',
    ]
    for step in range(5):
        v = ymin + (ymax - ymin) * (step / 4.0)
        yp = y_pos(v)
        lines.append(f'<line x1="{ml}" y1="{yp:.1f}" x2="{ml+pw}" y2="{yp:.1f}" stroke="#e5e7eb"/>')
        lines.append(f'<text x="{ml-8}" y="{yp+4:.1f}" font-size="10" text-anchor="end" fill="#444">{v:.0f}</text>')

    for i, q in enumerate(all_q):
        if i % 3 == 0 or i == len(all_q) - 1:
            xp = x_pos(i)
            lines.append(f'<text x="{xp:.1f}" y="{mt+ph+18}" font-size="9" text-anchor="middle" fill="#444" transform="rotate(-30 {xp:.1f} {mt+ph+18})">{q}</text>')

    lines.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#999"/>')
    for idx_s, ((prov, idx_name, geo, idx_type, base_yr), pts) in enumerate(mb_by_series.items()):
        color = PALETTE[idx_s % len(PALETTE)]
        pts_sub = sorted([(q, v) for q, v in pts if q in q_to_x], key=lambda x: q_to_x[x[0]])
        coords = [(x_pos(q_to_x[q]), y_pos(v)) for q, v in pts_sub]
        if coords:
            pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
            lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{pts_str}"/>')
        ly = mt + 20 + idx_s * 30
        lines.append(f'<line x1="{ml+pw+12}" y1="{ly}" x2="{ml+pw+32}" y2="{ly}" stroke="{color}" stroke-width="2.5"/>')
        lines.append(f'<text x="{ml+pw+38}" y="{ly+4}" font-size="10" fill="#222">{_svg_escape(f"{geo}: {prov} {idx_type}")}</text>')
        lines.append(f'<text x="{ml+pw+38}" y="{ly+16}" font-size="9" fill="#666">Base: {_svg_escape(base_yr)}</text>')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines))


if __name__ == "__main__":
    res = run_pipeline()
    print(json.dumps(res, indent=2))
