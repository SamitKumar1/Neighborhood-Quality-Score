"""Extract all Ghaziabad IPC crime heads from NCRB 2014-2022 Districtwise Excels
and 2022 Mega-City Excels (Table 1B.1 & 1B.4).

Outputs raw extracted JSON/CSV per year in ghaziabad_crime_data/raw/extracted_text/
and builds the tidy ghaziabad_crime_by_year.csv (NCRB portion) + flagged_cells.csv.
"""

from pathlib import Path
import json
import openpyxl
import pandas as pd


RAW_NCRB = Path("backend/research/crime/data/raw/ncrb")
RAW_TEXT = Path("backend/research/crime/data/interim/extracted_json")
OUT_DIR = Path("backend/research/crime/data/processed")


def unmerge_sheet(xlsx_path: Path) -> tuple[str, list[list]]:
    """Unmerge all cells in sheet 0 and return (sheet_name, 2D values list)."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=False, data_only=True)
    sname = wb.sheetnames[0]
    ws = wb[sname]
    for mr in list(ws.merged_cells.ranges):
        min_col, min_row, max_col, max_row = mr.bounds
        top_val = ws.cell(row=min_row, column=min_col).value
        ws.unmerge_cells(str(mr))
        for r in range(min_row, max_row + 1):
            for c in range(min_col, max_col + 1):
                if ws.cell(row=r, column=c).value is None:
                    ws.cell(row=r, column=c).value = top_val
    rows = [
        [ws.cell(row=r, column=c).value for c in range(1, ws.max_column + 1)]
        for r in range(1, ws.max_row + 1)
    ]
    wb.close()
    return sname, rows


def find_ghaziabad_row(rows: list[list]) -> tuple[int | None, list | None]:
    """Return (1-based row_num, row_values) for Ghaziabad."""
    for idx, row in enumerate(rows, start=1):
        if len(row) > 1 and isinstance(row[1], str) and "ghaziabad" in row[1].lower():
            return idx, row
    return None, None


def clean_str(val) -> str:
    return " ".join(str(val).split()) if val is not None else ""


def extract_2014_2016(year: int) -> tuple[list[dict], list[dict]]:
    """Extract flat-header NCRB Districtwise IPC files (2014-2016)."""
    path = RAW_NCRB / f"{year}/ncrb_{year}_districtwise_ipc.xlsx"
    sname, rows = unmerge_sheet(path)
    row_num, gzb = find_ghaziabad_row(rows)
    if gzb is None:
        raise ValueError(f"Ghaziabad not found in {path}")

    headers = [clean_str(c) for c in rows[1]]
    raw_dump = {"file": path.name, "sheet": sname, "row_num": row_num, "headers": headers, "values": gzb}
    (RAW_TEXT / f"ncrb_{year}_district_ghaziabad.json").write_text(json.dumps(raw_dump, indent=2, default=str))

    records, flagged = [], []
    report_name = f"NCRB Crime in India {year} - District-wise IPC Cases Reported ({path.name})"
    for col_idx in range(3, len(headers)):  # skip SL, District, YEAR
        head = headers[col_idx]
        val = gzb[col_idx]
        if not head:
            continue
        try:
            cnt = int(val)
        except (TypeError, ValueError):
            flagged.append({
                "year": year, "source": "NCRB", "area_type": "district", "area_name": "Ghaziabad",
                "crime_head": head, "raw_value": repr(val), "report_name": report_name,
                "page_number": f"{sname} row {row_num}", "reason": "Non-integer or missing cell"
            })
            continue
        records.append({
            "year": year, "source": "NCRB", "area_type": "district", "area_name": "Ghaziabad",
            "crime_head": head, "cases_registered": cnt, "report_name": report_name,
            "page_number": f"{sname} row {row_num}",
        })
    return records, flagged


def extract_2017_2022(year: int) -> tuple[list[dict], list[dict]]:
    """Extract multi-row-header NCRB Districtwise IPC files (2017-2022)."""
    path = RAW_NCRB / f"{year}/ncrb_{year}_districtwise_ipc.xlsx"
    sname, rows = unmerge_sheet(path)
    row_num, gzb = find_ghaziabad_row(rows)
    if gzb is None:
        raise ValueError(f"Ghaziabad not found in {path}")

    # Find which header rows exist before the column-number row ('1', '2', '3'...)
    num_row_idx = None
    for idx, r in enumerate(rows[:10]):
        if r[0] in (1, "1") and r[1] in (2, "2"):
            num_row_idx = idx
            break
    header_rows = list(range(1, num_row_idx)) if num_row_idx else [1, 2, 3, 4]

    headers = []
    for col_idx in range(len(rows[1])):
        # Most specific (deepest) non-empty header cell is the exact crime head printed
        deepest = ""
        for r_idx in header_rows:
            s = clean_str(rows[r_idx][col_idx])
            if s:
                deepest = s
        headers.append(deepest)

    raw_dump = {"file": path.name, "sheet": sname, "row_num": row_num, "headers": headers, "values": gzb}
    (RAW_TEXT / f"ncrb_{year}_district_ghaziabad.json").write_text(json.dumps(raw_dump, indent=2, default=str))

    records, flagged = [], []
    report_name = f"NCRB Crime in India {year} - Districtwise IPC Crimes ({path.name})"
    seen_heads = {}
    for col_idx in range(2, len(headers)):  # skip S. No, State/UT/District
        head = headers[col_idx]
        val = gzb[col_idx]
        if not head:
            continue
        # Disambiguate rare identical sub-labels (e.g., 'a) For Murder' under different parents)
        if head in seen_heads:
            parent = clean_str(rows[header_rows[1]][col_idx]) if len(header_rows) > 1 else ""
            if parent and parent != head:
                head = f"{parent} - {head}"
        seen_heads[head] = True

        try:
            cnt = int(val)
        except (TypeError, ValueError):
            flagged.append({
                "year": year, "source": "NCRB", "area_type": "district", "area_name": "Ghaziabad",
                "crime_head": head, "raw_value": repr(val), "report_name": report_name,
                "page_number": f"{sname} row {row_num}", "reason": "Non-integer or missing cell"
            })
            continue
        records.append({
            "year": year, "source": "NCRB", "area_type": "district", "area_name": "Ghaziabad",
            "crime_head": head, "cases_registered": cnt, "report_name": report_name,
            "page_number": f"{sname} row {row_num}",
        })
    return records, flagged


def extract_megacity_2022() -> tuple[list[dict], list[dict]]:
    """Extract Ghaziabad Metropolitan City IPC totals (2020-2022, Table 1B.1)
    and crime-head incidences (2022, Table 1B.4)."""
    records, flagged = [], []

    # Table 1B.1 (2020-2022 totals)
    p1 = RAW_NCRB / "mega_city/ncrb_2022_megacity_ipc_2020_2022.xlsx"
    s1, r1 = unmerge_sheet(p1)
    rn1, gzb1 = find_ghaziabad_row(r1)
    rep1 = f"NCRB Crime in India 2022 - Table 1B.1 ({p1.name})"
    for yr, cidx in [(2020, 2), (2021, 3), (2022, 4)]:
        records.append({
            "year": yr, "source": "NCRB", "area_type": "city", "area_name": "Ghaziabad (Metropolitan City)",
            "crime_head": "Total Cognizable IPC Crimes", "cases_registered": int(gzb1[cidx]),
            "report_name": rep1, "page_number": f"{s1} row {rn1}",
        })

    # Table 1B.4 (2022 crime-head-wise, Incidence 'I' columns only)
    p4 = RAW_NCRB / "mega_city/ncrb_2022_megacity_ipc_crimehead_2022.xlsx"
    s4, r4 = unmerge_sheet(p4)
    rn4, gzb4 = find_ghaziabad_row(r4)
    rep4 = f"NCRB Crime in India 2022 - Table 1B.4 ({p4.name})"

    # Locate the I/V/R subheader row
    ivr_row_idx = None
    for idx, r in enumerate(r4[:10]):
        if "I" in r and "V" in r and "R" in r:
            ivr_row_idx = idx
            break
    header_rows = list(range(2, ivr_row_idx)) if ivr_row_idx else [2, 3, 4, 5]

    raw_items = []
    seen = set()
    for col_idx in range(2, len(gzb4)):
        sub = clean_str(r4[ivr_row_idx][col_idx]) if ivr_row_idx is not None else ""
        if sub != "I":
            continue
        head = ""
        for r_idx in header_rows:
            s = clean_str(r4[r_idx][col_idx])
            if s:
                head = s
        if not head or head in seen:
            continue
        seen.add(head)
        val = gzb4[col_idx]
        raw_items.append((head, val))
        try:
            cnt = int(val)
        except (TypeError, ValueError):
            flagged.append({
                "year": 2022, "source": "NCRB", "area_type": "city", "area_name": "Ghaziabad (Metropolitan City)",
                "crime_head": head, "raw_value": repr(val), "report_name": rep4,
                "page_number": f"{s4} row {rn4}", "reason": "Non-integer or missing cell"
            })
            continue
        records.append({
            "year": 2022, "source": "NCRB", "area_type": "city", "area_name": "Ghaziabad (Metropolitan City)",
            "crime_head": head, "cases_registered": cnt, "report_name": rep4,
            "page_number": f"{s4} row {rn4}",
        })

    (RAW_TEXT / "ncrb_2022_megacity_ghaziabad.json").write_text(json.dumps(raw_items, indent=2, default=str))
    return records, flagged


def main() -> None:
    RAW_TEXT.mkdir(parents=True, exist_ok=True)
    all_records, all_flagged = [], []

    for yr in [2014, 2015, 2016]:
        recs, flg = extract_2014_2016(yr)
        all_records.extend(recs)
        all_flagged.extend(flg)
        print(f"NCRB {yr} (district): {len(recs)} crime heads, {len(flg)} flagged")

    for yr in [2017, 2018, 2019, 2020, 2021, 2022]:
        recs, flg = extract_2017_2022(yr)
        all_records.extend(recs)
        all_flagged.extend(flg)
        print(f"NCRB {yr} (district): {len(recs)} crime heads, {len(flg)} flagged")

    recs_city, flg_city = extract_megacity_2022()
    all_records.extend(recs_city)
    all_flagged.extend(flg_city)
    print(f"NCRB 2020-2022 (city): {len(recs_city)} crime heads, {len(flg_city)} flagged")

    df = pd.DataFrame(all_records)
    df.to_csv(OUT_DIR / "ghaziabad_crime_by_year.csv", index=False)

    df_flag = pd.DataFrame(all_flagged, columns=[
        "year", "source", "area_type", "area_name", "crime_head",
        "raw_value", "report_name", "page_number", "reason"
    ])
    df_flag.to_csv(OUT_DIR / "flagged_cells.csv", index=False)
    print(f"\nTOTAL NCRB rows: {len(df)} | Flagged cells: {len(df_flag)}")


if __name__ == "__main__":
    main()
