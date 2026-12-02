"""Extract Ghaziabad district crime statistics from UP Police SCRB PDFs (2014, 2015, 2016),
merge with NCRB 2014-2022 data, flag unreadable rotated cells, and compute source_differences.csv.
"""

from pathlib import Path
import json
import pdfplumber
import pandas as pd


RAW_UP = Path("backend/research/crime/data/raw/up_scrb")
RAW_TEXT = Path("backend/research/crime/data/interim/extracted_json")
OUT_DIR = Path("backend/research/crime/data/processed")


def clean_cell(val) -> str:
    return " ".join(str(val).split()) if val is not None else ""


def extract_table_row(pdf_path: Path, page_num: int) -> tuple[list[list[str]], list[str] | None]:
    """Return (table_rows, ghaziabad_row) from the main table on page_num (1-based)."""
    with pdfplumber.open(pdf_path) as pdf:
        tbls = pdf.pages[page_num - 1].extract_tables()
    if not tbls:
        return [], None
    tbl = [[clean_cell(c) for c in r] for r in tbls[-1]]
    gzb = None
    for r in tbl:
        if any("ghaziabad" in c.lower() for c in r):
            gzb = r
            break
    return tbl, gzb


def main() -> None:
    RAW_TEXT.mkdir(parents=True, exist_ok=True)
    up_records = []
    flagged = []

    # 1. TABLE-6 (Total Cognizable Cases IPC) & TABLE-7 (Total Cognizable Cases LL & SA)
    t6_configs = [
        ("2014/CrimeinUttarPradesh2014.pdf", 21, "UP Police SCRB - Crime in Uttar Pradesh 2014", "TABLE-6", "Total Cognizable Cases (IPC)", [(2010, 2), (2011, 3), (2012, 4), (2013, 5), (2014, 6)]),
        ("2015/Crime_in_U_P_2015.pdf", 19, "UP Police SCRB - Crime in Uttar Pradesh 2015", "TABLE-6", "Total Cognizable Cases (IPC)", [(2015, 6)]),
        ("2016/CrimeinUP2016.pdf", 31, "UP Police SCRB - Crime in Uttar Pradesh 2016", "TABLE-6", "Total Cognizable Cases (IPC)", [(2016, 6)]),
    ]
    t7_configs = [
        ("2014/CrimeinUttarPradesh2014.pdf", 24, "UP Police SCRB - Crime in Uttar Pradesh 2014", "TABLE-7", "Total Cognizable Cases (LL & SA)", [(2010, 2), (2011, 3), (2012, 4), (2013, 5), (2014, 6)]),
        ("2015/Crime_in_U_P_2015.pdf", 22, "UP Police SCRB - Crime in Uttar Pradesh 2015", "TABLE-7", "Total Cognizable Cases (LL & SA)", [(2015, 6)]),
        ("2016/CrimeinUP2016.pdf", 34, "UP Police SCRB - Crime in Uttar Pradesh 2016", "TABLE-7", "Total Cognizable Cases (LL & SA)", [(2016, 6)]),
    ]

    for fname, page, rep, tbl_id, head_name, yr_cols in t6_configs + t7_configs:
        tbl, gzb = extract_table_row(RAW_UP / fname, page)
        (RAW_TEXT / f"up_scrb_{fname}_{tbl_id}_p{page}.json").write_text(json.dumps({"headers": tbl[:2], "ghaziabad": gzb}, indent=2))
        if not gzb:
            flagged.append({"year": "", "source": "UP_SCRB", "area_type": "district", "area_name": "Ghaziabad", "crime_head": head_name, "raw_value": "", "report_name": rep, "page_number": str(page), "reason": f"Ghaziabad row not found in {tbl_id}"})
            continue
        for yr, cidx in yr_cols:
            up_records.append({
                "year": yr, "source": "UP_SCRB", "area_type": "district", "area_name": "Ghaziabad",
                "crime_head": head_name, "cases_registered": int(gzb[cidx]),
                "report_name": rep, "page_number": str(page),
            })

    # 2. Crime Against Property (Table 8 Contd / 8A / 8B) - clean portrait tables
    prop_configs = [
        ("2014/CrimeinUttarPradesh2014.pdf", 35, 2014, "UP Police SCRB - Crime in Uttar Pradesh 2014",
         ["Dacoity With Murder", "Other Dacoity", "Robbery", "Criminal Trespass / Burglary", "Theft", "Criminal Breach of Trust", "Cheating", "Forgery", "Total Crime Against Property"]),
        ("2015/Crime_in_U_P_2015.pdf", 33, 2015, "UP Police SCRB - Crime in Uttar Pradesh 2015",
         ["Dacoity With Murder", "Other Dacoity", "Robbery", "Criminal Trespass / Burglary", "Theft", "Criminal Breach of Trust", "Cheating", "Forgery", "Total Crime Against Property"]),
        ("2016/CrimeinUP2016.pdf", 54, 2016, "UP Police SCRB - Crime in Uttar Pradesh 2016",
         ["Dacoity With Murder", "Other Dacoity", "Robbery", "Criminal Trespass / Burglary", "Total Theft", "Auto Theft", "Criminal Breach of Trust", "Cheating", "Forgery", "Total Crime Against Property"]),
    ]
    for fname, page, yr, rep, heads in prop_configs:
        tbl, gzb = extract_table_row(RAW_UP / fname, page)
        (RAW_TEXT / f"up_scrb_{yr}_property_p{page}.json").write_text(json.dumps({"headers": tbl[:3], "ghaziabad": gzb}, indent=2))
        if gzb and len(gzb) >= 2 + len(heads):
            for idx, head in enumerate(heads):
                val = gzb[2 + idx]
                try:
                    cnt = int(val)
                    up_records.append({
                        "year": yr, "source": "UP_SCRB", "area_type": "district", "area_name": "Ghaziabad",
                        "crime_head": head, "cases_registered": cnt,
                        "report_name": rep, "page_number": str(page),
                    })
                except ValueError:
                    flagged.append({"year": yr, "source": "UP_SCRB", "area_type": "district", "area_name": "Ghaziabad", "crime_head": head, "raw_value": repr(val), "report_name": rep, "page_number": str(page), "reason": "Non-integer cell"})

    # 3. Offences Against Public Tranquillity (2016 Table 8A p.48)
    tbl_pt, gzb_pt = extract_table_row(RAW_UP / "2016/CrimeinUP2016.pdf", 48)
    (RAW_TEXT / "up_scrb_2016_public_tranquillity_p48.json").write_text(json.dumps({"headers": tbl_pt[:3], "ghaziabad": gzb_pt}, indent=2))
    pt_heads = ["Unlawful Assembly (Sec 143, 144 & 145 IPC)", "Rioting", "Offences Promoting Enmity Between Different Groups", "Total Offences against Public Tranquility"]
    if gzb_pt and len(gzb_pt) >= 2 + len(pt_heads):
        for idx, head in enumerate(pt_heads):
            up_records.append({
                "year": 2016, "source": "UP_SCRB", "area_type": "district", "area_name": "Ghaziabad",
                "crime_head": head, "cases_registered": int(gzb_pt[2 + idx]),
                "report_name": "UP Police SCRB - Crime in Uttar Pradesh 2016", "page_number": "48",
            })

    # 4. Flag rotated/reversed Table-8 (Crime Against Body) in 2014 (p.30) and 2015 (p.28)
    flagged.append({
        "year": 2014, "source": "UP_SCRB", "area_type": "district", "area_name": "Ghaziabad",
        "crime_head": "Crime Against Body (Table 8)", "raw_value": "Rotated/reversed text (e.g. 'TSNIAGA LATOT EMIRC YDOB')",
        "report_name": "UP Police SCRB - Crime in Uttar Pradesh 2014", "page_number": "30",
        "reason": "Landscape/rotated table text extracted reversed by pdfplumber; skipped rather than guessing values"
    })
    flagged.append({
        "year": 2015, "source": "UP_SCRB", "area_type": "district", "area_name": "Ghaziabad",
        "crime_head": "Crime Against Body (Table 8)", "raw_value": "Rotated/reversed text (e.g. 'TSNIAGA LATOT EMIRC YDOB')",
        "report_name": "UP Police SCRB - Crime in Uttar Pradesh 2015", "page_number": "28",
        "reason": "Landscape/rotated table text extracted reversed by pdfplumber; skipped rather than guessing values"
    })

    # Merge UP_SCRB + NCRB
    df_ncrb = pd.read_csv(OUT_DIR / "ghaziabad_crime_by_year.csv")
    df_ncrb = df_ncrb[df_ncrb["source"] == "NCRB"]  # idempotent if re-run
    df_up = pd.DataFrame(up_records)
    df_all = pd.concat([df_up, df_ncrb], ignore_index=True)
    df_all.to_csv(OUT_DIR / "ghaziabad_crime_by_year.csv", index=False)

    df_flag = pd.DataFrame(flagged, columns=[
        "year", "source", "area_type", "area_name", "crime_head",
        "raw_value", "report_name", "page_number", "reason"
    ])
    df_flag.to_csv(OUT_DIR / "flagged_cells.csv", index=False)

    # 5. Cross-check UP_SCRB vs NCRB for overlapping years (2014, 2015, 2016)
    # Map equivalent crime heads between UP_SCRB and NCRB where wording differs slightly
    comparisons = [
        (2014, "Total Cognizable Cases (IPC)", "Total Cognizable IPC crimes"),
        (2015, "Total Cognizable Cases (IPC)", "Total Cognizable IPC crimes"),
        (2016, "Total Cognizable Cases (IPC)", "Total Cognizable IPC crimes"),
        (2014, "Robbery", "Robbery"),
        (2015, "Robbery", "Robbery"),
        (2016, "Robbery", "Robbery"),
        (2014, "Theft", "Theft"),
        (2015, "Theft", "Theft"),
        (2016, "Total Theft", "Theft"),
        (2014, "Criminal Breach of Trust", "Criminal Breach of Trust"),
        (2015, "Criminal Breach of Trust", "Criminal Breach of Trust"),
        (2016, "Criminal Breach of Trust", "Criminal Breach of Trust"),
        (2014, "Cheating", "Cheating"),
        (2015, "Cheating", "Cheating"),
        (2016, "Cheating", "Cheating"),
    ]
    diffs = []
    matched_pairs = 0
    for yr, up_head, ncrb_head in comparisons:
        up_val = df_up[(df_up["year"] == yr) & (df_up["crime_head"] == up_head)]["cases_registered"]
        nc_val = df_ncrb[(df_ncrb["year"] == yr) & (df_ncrb["area_type"] == "district") & (df_ncrb["crime_head"] == ncrb_head)]["cases_registered"]
        if len(up_val) == 1 and len(nc_val) == 1:
            matched_pairs += 1
            u, n = int(up_val.iloc[0]), int(nc_val.iloc[0])
            if u != n:
                diffs.append({
                    "year": yr, "area_type": "district", "area_name": "Ghaziabad",
                    "up_scrb_crime_head": up_head, "ncrb_crime_head": ncrb_head,
                    "up_scrb_cases": u, "ncrb_cases": n, "difference_up_minus_ncrb": u - n,
                })
    df_diff = pd.DataFrame(diffs, columns=[
        "year", "area_type", "area_name", "up_scrb_crime_head", "ncrb_crime_head",
        "up_scrb_cases", "ncrb_cases", "difference_up_minus_ncrb"
    ])
    df_diff.to_csv(OUT_DIR / "source_differences.csv", index=False)

    print(f"UP_SCRB rows: {len(df_up)} | NCRB rows: {len(df_ncrb)} | Combined: {len(df_all)}")
    print(f"Flagged cells: {len(df_flag)} | Matched pairs checked: {matched_pairs} | Source differences: {len(df_diff)}")
    if not df_diff.empty:
        print("\nSource differences preview:")
        print(df_diff.to_string(index=False))


if __name__ == "__main__":
    main()
