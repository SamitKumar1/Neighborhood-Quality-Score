"""Standalone golden-value snapshot extractor and Excel (.xlsx) generator for Vasundhara.

CRITICAL INDEPENDENCE RULE:
This script NEVER imports `app.scoring.normalizer`, `app.scoring.aggregator`, or `app.scoring.engine`.
It extracts raw DB records into a frozen JSON snapshot and independently computes
all CPCB sub-indices, seasonal means, NDVI linear scaling, exponential distance decays,
hyperbolic normalizations, domain scores, and overall V0.1 composite score, emitting a
genuine multi-sheet OpenXML `.xlsx` workbook with live Excel formulas.
"""

import json
import math
import zipfile
from datetime import date
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from sqlalchemy import text

from app.database.connection import SessionLocal

REPO_ROOT = Path(__file__).resolve().parents[3]
SNAPSHOT_PATH = Path(__file__).resolve().parent / "vasundhara_input_snapshot.json"
XLSX_PATH = REPO_ROOT / "docs" / "phase5_golden_value_vasundhara.xlsx"


def _col_letter(idx_1based: int) -> str:
    res = ""
    n = idx_1based
    while n > 0:
        n, rem = divmod(n - 1, 26)
        res = chr(65 + rem) + res
    return res


def _build_xlsx(sheets: list[tuple[str, list[list[Any]]]], out_path: Path) -> None:
    """Create a valid multi-sheet OpenXML .xlsx file supporting numbers, strings, and '=' formulas."""
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    wb_sheets = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for i, (name, _) in enumerate(sheets, start=1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        wb_sheets.append(f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>')
        wb_rels.append(
            f'<Relationship Id="rId{i}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{i}.xml"/>'
        )
    wb_rels.append(
        f'<Relationship Id="rId{len(sheets)+1}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
    )
    wb_rels.append("</Relationships>")
    content_types.append("</Types>")

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<sheets>" + "".join(wb_sheets) + "</sheets></workbook>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="2"><fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill></fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
        "</styleSheet>"
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", "".join(wb_rels))
        zf.writestr("xl/styles.xml", styles_xml)

        for idx, (_, rows) in enumerate(sheets, start=1):
            row_xmls = []
            for r_i, row in enumerate(rows, start=1):
                cells = []
                style_attr = ' s="1"' if r_i == 1 else ""
                for c_i, val in enumerate(row, start=1):
                    ref = f"{_col_letter(c_i)}{r_i}"
                    if val is None or val == "":
                        continue
                    if isinstance(val, tuple) and len(val) == 2 and str(val[0]).startswith("="):
                        formula, cached = val
                        f_str = escape(formula[1:])
                        if isinstance(cached, (int, float)):
                            cells.append(f'<c r="{ref}"{style_attr}><f>{f_str}</f><v>{cached}</v></c>')
                        else:
                            cells.append(f'<c r="{ref}" t="str"{style_attr}><f>{f_str}</f><v>{escape(str(cached))}</v></c>')
                    elif isinstance(val, (int, float)) and not isinstance(val, bool):
                        cells.append(f'<c r="{ref}"{style_attr}><v>{val}</v></c>')
                    else:
                        cells.append(f'<c r="{ref}" t="inlineStr"{style_attr}><is><t>{escape(str(val))}</t></is></c>')
                row_xmls.append(f'<row r="{r_i}">{"".join(cells)}</row>')
            sheet_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f'<sheetData>{"".join(row_xmls)}</sheetData></worksheet>'
            )
            zf.writestr(f"xl/worksheets/sheet{idx}.xml", sheet_xml)


def extract_raw_snapshot() -> dict[str, Any]:
    with SessionLocal() as s:
        loc = s.execute(
            text("SELECT id, locality_code, name, latitude, longitude, coordinate_confidence, coordinate_source FROM localities WHERE locality_code='vasundhara'")
        ).mappings().one()
        loc_id = loc["id"]

        stn = s.execute(
            text("""
                SELECT a.id, a.station_code, a.official_name, a.location_name, la.distance_km
                FROM locality_accessibility la
                JOIN aqi_stations a ON a.id = la.aqi_station_id
                WHERE la.locality_id = :lid AND la.target_entity_type = 'aqi_station'
                ORDER BY la.distance_km ASC LIMIT 1
            """),
            {"lid": loc_id},
        ).mappings().one()

        aqi_rows = s.execute(
            text("""
                SELECT o.observed_date, o.pollutant_code, o.value
                FROM aqi_observations o
                JOIN source_datasets sd ON sd.id = o.source_dataset_id
                WHERE o.station_id = :sid
                  AND sd.dataset_code = 'cpcb_historical_24h_v1'
                  AND o.observed_date BETWEEN '2025-12-01' AND '2026-11-30'
                  AND o.pollutant_code IN ('PM2.5', 'PM10', 'NO2', 'SO2', 'NH3')
                ORDER BY o.observed_date ASC, o.pollutant_code ASC
            """),
            {"sid": stn["id"]},
        ).mappings().all()

        ndvi = s.execute(
            text("""
                SELECT season_tag, acquisition_date, processing_baseline, cloud_pct, veg_pct_gt_0_20, mean_ndvi, scene_id
                FROM green_cover_observations
                WHERE locality_id = :lid AND season_tag = 'latest_post_monsoon'
                ORDER BY acquisition_date DESC LIMIT 1
            """),
            {"lid": loc_id},
        ).mappings().one()

        edu_rows = s.execute(
            text("""
                SELECT ef.facility_code, ef.name, ef.facility_type, la.distance_km
                FROM locality_accessibility la
                JOIN education_facilities ef ON ef.id = la.education_facility_id
                WHERE la.locality_id = :lid AND ef.facility_type = 'school' AND la.distance_km <= 5.0
                ORDER BY la.distance_km ASC
            """),
            {"lid": loc_id},
        ).mappings().all()

        hc_rows = s.execute(
            text("""
                SELECT hf.facility_code, hf.name, hf.facility_category, la.distance_km
                FROM locality_accessibility la
                JOIN healthcare_facilities hf ON hf.id = la.healthcare_facility_id
                WHERE la.locality_id = :lid AND hf.facility_category IN ('hospital', 'clinic') AND la.distance_km <= 5.0
                ORDER BY hf.facility_category ASC, la.distance_km ASC
            """),
            {"lid": loc_id},
        ).mappings().all()

        tr_rows = s.execute(
            text("""
                SELECT ti.infra_code, ti.name, ti.infra_type, la.distance_km
                FROM locality_accessibility la
                JOIN transit_infrastructure ti ON ti.id = la.transit_infrastructure_id
                WHERE la.locality_id = :lid
                  AND ti.infra_type IN ('metro_station', 'rrts_station')
                  AND ti.operational_status IN ('operational', 'completed')
                  AND la.distance_km <= 10.0
                ORDER BY ti.infra_type ASC, la.distance_km ASC
            """),
            {"lid": loc_id},
        ).mappings().all()

    by_date: dict[str, dict[str, float | None]] = {}
    for r in aqi_rows:
        d_str = r["observed_date"].isoformat()
        by_date.setdefault(d_str, {})[r["pollutant_code"]] = float(r["value"]) if r["value"] is not None else None

    snapshot = {
        "methodology_version": "v0.1-frozen",
        "score_as_of_date": "2026-12-01",
        "locality": {
            "locality_code": loc["locality_code"],
            "name": loc["name"],
            "latitude": float(loc["latitude"]),
            "longitude": float(loc["longitude"]),
            "coordinate_confidence": loc["coordinate_confidence"],
            "coordinate_source": loc["coordinate_source"],
        },
        "aqi": {
            "station_code": stn["station_code"],
            "station_name": stn["location_name"],
            "station_distance_km": float(stn["distance_km"]),
            "window": "2025-12-01 to 2026-11-30",
            "daily_observations": [{"date": k, **v} for k, v in sorted(by_date.items())],
        },
        "green_cover": {
            "season_tag": ndvi["season_tag"],
            "acquisition_date": ndvi["acquisition_date"].isoformat(),
            "processing_baseline": ndvi["processing_baseline"],
            "cloud_pct": float(ndvi["cloud_pct"]),
            "veg_pct_gt_0_20": float(ndvi["veg_pct_gt_0_20"]),
            "mean_ndvi": float(ndvi["mean_ndvi"]),
            "scene_id": ndvi["scene_id"],
        },
        "education_schools": [
            {"code": r["facility_code"], "name": r["name"], "distance_km": float(r["distance_km"])}
            for r in edu_rows
        ],
        "healthcare_hospitals": [
            {"code": r["facility_code"], "name": r["name"], "distance_km": float(r["distance_km"])}
            for r in hc_rows if r["facility_category"] == "hospital"
        ],
        "healthcare_clinics": [
            {"code": r["facility_code"], "name": r["name"], "distance_km": float(r["distance_km"])}
            for r in hc_rows if r["facility_category"] == "clinic"
        ],
        "transit_metro": [
            {"code": r["infra_code"], "name": r["name"], "distance_km": float(r["distance_km"])}
            for r in tr_rows if r["infra_type"] == "metro_station"
        ],
        "transit_rrts": [
            {"code": r["infra_code"], "name": r["name"], "distance_km": float(r["distance_km"])}
            for r in tr_rows if r["infra_type"] == "rrts_station"
        ],
    }
    SNAPSHOT_PATH.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    return snapshot


def _ind_cpcb_subindex(pol: str, val: float | None) -> float | None:
    if val is None:
        return None
    bps = {
        "PM2.5": [(0,30,0,50),(30,60,50,100),(60,90,100,200),(90,120,200,300),(120,250,300,400),(250,500,400,500)],
        "PM10":  [(0,50,0,50),(50,100,50,100),(100,250,100,200),(250,350,200,300),(350,430,300,400),(430,600,400,500)],
        "NO2":   [(0,40,0,50),(40,80,50,100),(80,180,100,200),(180,280,200,300),(280,400,300,400),(400,800,400,500)],
        "SO2":   [(0,40,0,50),(40,80,50,100),(80,380,100,200),(380,800,200,300),(800,1600,300,400),(1600,3200,400,500)],
        "NH3":   [(0,200,0,50),(200,400,50,100),(400,800,100,200),(800,1200,200,300),(1200,1800,300,400),(1800,3600,400,500)],
    }[pol]
    for blo, bhi, ilo, ihi in bps[:-1]:
        if val <= bhi:
            return ilo + (ihi - ilo) / (bhi - blo) * (val - blo)
    blo, bhi, ilo, ihi = bps[-1]
    return min(500.0, ilo + (ihi - ilo) / (bhi - blo) * (val - blo))


def _excel_si_formula(cell: str, pol: str) -> str:
    if pol == "PM2.5":
        return (f'=IF({cell}="","",IF({cell}<=30,50/30*{cell},IF({cell}<=60,50+50/30*({cell}-30),'
                f'IF({cell}<=90,100+100/30*({cell}-60),IF({cell}<=120,200+100/30*({cell}-90),'
                f'IF({cell}<=250,300+100/130*({cell}-120),MIN(500,400+100/250*({cell}-250))))))))')
    if pol == "PM10":
        return (f'=IF({cell}="","",IF({cell}<=50,{cell},IF({cell}<=100,50+({cell}-50),'
                f'IF({cell}<=250,100+100/150*({cell}-100),IF({cell}<=350,200+({cell}-250),'
                f'IF({cell}<=430,300+100/80*({cell}-350),MIN(500,400+100/170*({cell}-430))))))))')
    if pol == "NO2":
        return (f'=IF({cell}="","",IF({cell}<=40,50/40*{cell},IF({cell}<=80,50+50/40*({cell}-40),'
                f'IF({cell}<=180,100+({cell}-80),IF({cell}<=280,200+({cell}-180),'
                f'IF({cell}<=400,300+100/120*({cell}-280),MIN(500,400+100/400*({cell}-400))))))))')
    if pol == "SO2":
        return (f'=IF({cell}="","",IF({cell}<=40,50/40*{cell},IF({cell}<=80,50+50/40*({cell}-40),'
                f'IF({cell}<=380,100+100/300*({cell}-80),IF({cell}<=800,200+100/420*({cell}-380),'
                f'IF({cell}<=1600,300+100/800*({cell}-800),MIN(500,400+100/1600*({cell}-1600))))))))')
    return (f'=IF({cell}="","",IF({cell}<=200,50/200*{cell},IF({cell}<=400,50+50/200*({cell}-200),'
            f'IF({cell}<=800,100+100/400*({cell}-400),IF({cell}<=1200,200+100/400*({cell}-800),'
            f'IF({cell}<=1800,300+100/600*({cell}-1200),MIN(500,400+100/1800*({cell}-1800))))))))')


def build_workbook(snap: dict[str, Any]) -> dict[str, Any]:
    # 1. AQI Daily Sheet
    aqi_sheet = [[
        "date", "season", "PM2.5", "PM10", "NO2", "SO2", "NH3",
        "valid_cnt", "has_pm", "eligible",
        "SI_PM25", "SI_PM10", "SI_NO2", "SI_SO2", "SI_NH3", "daily_aqi"
    ]]
    season_lists: dict[str, list[float]] = {"DJF": [], "MAM": [], "JJAS": [], "ON": []}
    for r_idx, d in enumerate(snap["aqi"]["daily_observations"], start=2):
        dt = date.fromisoformat(d["date"])
        seas = "DJF" if dt.month in (12, 1, 2) else ("MAM" if dt.month in (3, 4, 5) else ("JJAS" if dt.month in (6, 7, 8, 9) else "ON"))
        vals = {p: d.get(p) for p in ("PM2.5", "PM10", "NO2", "SO2", "NH3")}
        non_null = sum(1 for v in vals.values() if v is not None)
        has_pm = 1 if (vals["PM2.5"] is not None or vals["PM10"] is not None) else 0
        elig = 1 if (non_null >= 3 and has_pm == 1) else 0
        sis = {p: _ind_cpcb_subindex(p, vals[p]) for p in vals}
        daily_aqi = max(v for v in sis.values() if v is not None) if elig else None
        if daily_aqi is not None:
            season_lists[seas].append(daily_aqi)

        aqi_sheet.append([
            d["date"], seas, vals["PM2.5"], vals["PM10"], vals["NO2"], vals["SO2"], vals["NH3"],
            (f"=COUNT(C{r_idx}:G{r_idx})", non_null),
            (f'=IF(OR(C{r_idx}<>"",D{r_idx}<>""),1,0)', has_pm),
            (f"=IF(AND(H{r_idx}>=3,I{r_idx}=1),1,0)", elig),
            (_excel_si_formula(f"C{r_idx}", "PM2.5"), sis["PM2.5"] if sis["PM2.5"] is not None else ""),
            (_excel_si_formula(f"D{r_idx}", "PM10"), sis["PM10"] if sis["PM10"] is not None else ""),
            (_excel_si_formula(f"E{r_idx}", "NO2"), sis["NO2"] if sis["NO2"] is not None else ""),
            (_excel_si_formula(f"F{r_idx}", "SO2"), sis["SO2"] if sis["SO2"] is not None else ""),
            (_excel_si_formula(f"G{r_idx}", "NH3"), sis["NH3"] if sis["NH3"] is not None else ""),
            (f'=IF(J{r_idx}=1,MAX(K{r_idx}:O{r_idx}),"")', daily_aqi if daily_aqi is not None else ""),
        ])

    last_aqi_row = len(aqi_sheet)
    seas_means = {k: sum(v) / len(v) for k, v in season_lists.items()}
    eq_aqi = sum(seas_means.values()) / 4.0
    pts = [(0, 100), (50, 85), (100, 70), (200, 45), (300, 20), (400, 5), (500, 0)]
    aqi_norm = 0.0
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        if eq_aqi <= x1:
            aqi_norm = y0 + (y1 - y0) / (x1 - x0) * (eq_aqi - x0)
            break

    # 2. AQI Seasonal Summary Sheet
    aqi_seas_sheet = [
        ["Season", "Eligible_Days", "Seasonal_Mean_AQI"],
        ["DJF", (f'=COUNTIFS(AQI_SubIndex_Daily!B2:B{last_aqi_row},"DJF",AQI_SubIndex_Daily!J2:J{last_aqi_row},1)', len(season_lists["DJF"])),
         (f'=AVERAGEIFS(AQI_SubIndex_Daily!P2:P{last_aqi_row},AQI_SubIndex_Daily!B2:B{last_aqi_row},"DJF")', seas_means["DJF"])],
        ["MAM", (f'=COUNTIFS(AQI_SubIndex_Daily!B2:B{last_aqi_row},"MAM",AQI_SubIndex_Daily!J2:J{last_aqi_row},1)', len(season_lists["MAM"])),
         (f'=AVERAGEIFS(AQI_SubIndex_Daily!P2:P{last_aqi_row},AQI_SubIndex_Daily!B2:B{last_aqi_row},"MAM")', seas_means["MAM"])],
        ["JJAS", (f'=COUNTIFS(AQI_SubIndex_Daily!B2:B{last_aqi_row},"JJAS",AQI_SubIndex_Daily!J2:J{last_aqi_row},1)', len(season_lists["JJAS"])),
         (f'=AVERAGEIFS(AQI_SubIndex_Daily!P2:P{last_aqi_row},AQI_SubIndex_Daily!B2:B{last_aqi_row},"JJAS")', seas_means["JJAS"])],
        ["ON", (f'=COUNTIFS(AQI_SubIndex_Daily!B2:B{last_aqi_row},"ON",AQI_SubIndex_Daily!J2:J{last_aqi_row},1)', len(season_lists["ON"])),
         (f'=AVERAGEIFS(AQI_SubIndex_Daily!P2:P{last_aqi_row},AQI_SubIndex_Daily!B2:B{last_aqi_row},"ON")', seas_means["ON"])],
        ["Equal_Season_Annual_AQI", (f"=SUM(B2:B5)", sum(len(v) for v in season_lists.values())), ("=AVERAGE(C2:C5)", eq_aqi)],
        ["Normalized_AQI_Score_0_100", "", (
            "=IF(C6<=50,100-0.3*C6,IF(C6<=100,85-0.3*(C6-50),IF(C6<=200,70-0.25*(C6-100),"
            "IF(C6<=300,45-0.25*(C6-200),IF(C6<=400,20-0.15*(C6-300),MAX(0,5-0.05*(C6-400)))))))",
            aqi_norm
        )],
    ]

    # 3. NDVI Green Cover Sheet
    veg_pct = snap["green_cover"]["veg_pct_gt_0_20"]
    ndvi_norm = min(100.0, veg_pct / 60.0 * 100.0)
    ndvi_sheet = [
        ["Metric", "Value", "Formula_Notes"],
        ["Acquisition_Date", snap["green_cover"]["acquisition_date"], "Fixed Post-Monsoon PB>=4.00"],
        ["Processing_Baseline", snap["green_cover"]["processing_baseline"], ">=4.00 required"],
        ["Cloud_Pct", snap["green_cover"]["cloud_pct"], "<=15.0% required"],
        ["Veg_Pct_GT_0_20", veg_pct, "Raw Sentinel-2 percentage"],
        ["Max_Pct_Anchor", 60.0, "Absolute urban vegetation ceiling"],
        ["Normalized_Green_Score_0_100", ("=MIN(100, B5/B6*100)", ndvi_norm), "Linear capped [0, 60%] -> [0, 100]"],
    ]

    # 4. Accessibility Decay Sheet
    acc_sheet = [["Indicator", "Facility_Code", "Facility_Name", "Distance_km", "d0_km", "A50", "Decay_Term_exp_minus_d_over_d0"]]
    configs = [
        ("IND-EDU-01_school", snap["education_schools"], 1.5, 5.0),
        ("IND-HC-01_hospital", snap["healthcare_hospitals"], 2.5, 10.0),
        ("IND-HC-02_clinic", snap["healthcare_clinics"], 1.5, 3.0),
        ("IND-TRN-01_metro", snap["transit_metro"], 1.5, 1.5),
        ("IND-TRN-02_rrts", snap["transit_rrts"], 2.5, 0.5),
    ]
    row_ranges: dict[str, tuple[int, int, float]] = {}
    acc_scores: dict[str, tuple[float, float]] = {}
    for ind_label, items, d0, a50 in configs:
        start_r = len(acc_sheet) + 1
        a_sum = 0.0
        for item in items:
            r_num = len(acc_sheet) + 1
            term = math.exp(-item["distance_km"] / d0)
            a_sum += term
            acc_sheet.append([
                ind_label, item["code"], item["name"] or "", item["distance_km"], d0, a50,
                (f"=EXP(-D{r_num}/E{r_num})", term)
            ])
        end_r = len(acc_sheet)
        row_ranges[ind_label] = (start_r, end_r, a50)
        acc_scores[ind_label] = (a_sum, 100.0 * a_sum / (a_sum + a50))

    # Append summary table inside Accessibility_Decay (columns I..L) starting row 1
    acc_summary_rows = [
        ["Indicator_Summary", "Raw_Decay_A", "A50", "Normalized_Score_0_100"],
    ]
    for ind_label, (sr, er, a50) in row_ranges.items():
        a_sum, s_val = acc_scores[ind_label]
        r_idx = len(acc_summary_rows) + 1
        acc_summary_rows.append([
            ind_label,
            (f"=SUM(G{sr}:G{er})", a_sum),
            a50,
            (f"=100*J{r_idx}/(J{r_idx}+K{r_idx})", s_val),
        ])
    for i, srow in enumerate(acc_summary_rows):
        while len(acc_sheet[i]) < 8:
            acc_sheet[i].append("")
        acc_sheet[i].extend(srow)

    # Domain aggregations
    d_aqi = aqi_norm
    d_grn = ndvi_norm
    d_edu = acc_scores["IND-EDU-01_school"][1]
    d_hc = 0.65 * acc_scores["IND-HC-01_hospital"][1] + 0.35 * acc_scores["IND-HC-02_clinic"][1]
    d_trn = 0.65 * acc_scores["IND-TRN-01_metro"][1] + 0.35 * acc_scores["IND-TRN-02_rrts"][1]
    overall_exact = 0.25 * d_aqi + 0.25 * d_trn + 0.20 * d_hc + 0.15 * d_edu + 0.15 * d_grn

    summary_sheet = [
        ["Domain / Metric", "Sub_Indicator_Formula_Source", "Domain_Weight", "Normalized_Domain_Score", "Weighted_Contribution"],
        ["Air Quality", "IND-AQI-01 (CPCB 5-pollutant equal-season)", 0.25, ("=AQI_Seasonal_Summary!C7", d_aqi), ("=C2*D2", 0.25 * d_aqi)],
        ["Operational Transit", "0.65*Metro + 0.35*RRTS", 0.25, ("=0.65*Accessibility_Decay!L5+0.35*Accessibility_Decay!L6", d_trn), ("=C3*D3", 0.25 * d_trn)],
        ["Healthcare Accessibility", "0.65*Hospital + 0.35*Clinic", 0.20, ("=0.65*Accessibility_Decay!L3+0.35*Accessibility_Decay!L4", d_hc), ("=C4*D4", 0.20 * d_hc)],
        ["Education Accessibility", "IND-EDU-01 (Schools)", 0.15, ("=Accessibility_Decay!L2", d_edu), ("=C5*D5", 0.15 * d_edu)],
        ["Green Environment", "IND-GRN-01 (Sentinel-2 NDVI > 0.20)", 0.15, ("=NDVI_Green_Cover!B7", d_grn), ("=C6*D6", 0.15 * d_grn)],
        ["Overall_Exact_Score", "Sum of Domain Contributions", ("=SUM(C2:C6)", 1.0), "", ("=SUM(E2:E6)", overall_exact)],
        ["Overall_Rounded_Score", "ROUND(Overall_Exact_Score, 0)", "", "", ("=ROUND(E7,0)", round(overall_exact))],
    ]

    _build_xlsx(
        [
            ("Summary_Comparison", summary_sheet),
            ("AQI_Seasonal_Summary", aqi_seas_sheet),
            ("NDVI_Green_Cover", ndvi_sheet),
            ("Accessibility_Decay", acc_sheet),
            ("AQI_SubIndex_Daily", aqi_sheet),
        ],
        XLSX_PATH,
    )

    return {
        "equal_season_aqi": eq_aqi,
        "domains": {
            "air_quality": d_aqi,
            "operational_transit": d_trn,
            "healthcare": d_hc,
            "education": d_edu,
            "green_environment": d_grn,
        },
        "overall_exact": overall_exact,
        "overall_rounded": round(overall_exact),
        "accessibility_raw_A": {k: v[0] for k, v in acc_scores.items()},
        "accessibility_norm": {k: v[1] for k, v in acc_scores.items()},
    }


if __name__ == "__main__":
    snap = extract_raw_snapshot()
    res = build_workbook(snap)
    print("Snapshot saved:", SNAPSHOT_PATH)
    print("Workbook saved:", XLSX_PATH)
    print("Independent golden results:", json.dumps(res, indent=2))
