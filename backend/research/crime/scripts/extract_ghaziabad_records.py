"""Extract Ghaziabad records from official NCRB Excel files and Ghaziabad
police station metadata from the official district directory HTML.

Outputs:
  - backend/research/crime/processed/ghaziabad_crime_sample.csv
  - backend/research/crime/processed/ghaziabad_police_stations.csv

Run from repository root:
    python3 backend/research/crime/scripts/extract_ghaziabad_records.py
"""

from pathlib import Path
from bs4 import BeautifulSoup
import openpyxl
import pandas as pd


RAW_NCRB_DIR = Path("backend/research/crime/data/raw/ncrb")
RAW_GZB_HTML = Path("backend/research/crime/data/raw/ghaziabad_police/ghaziabad_nic_police_stations.html")
PROCESSED_DIR = Path("backend/research/crime/data/processed")


def unmerge_and_read(xlsx_path: Path, header_rows: list[int]) -> tuple[list[str], list[list]]:
    """Load sheet 0, unmerge header cells, and return resolved headers + all rows."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=False, data_only=True)
    ws = wb[wb.sheetnames[0]]
    for merged_range in list(ws.merged_cells.ranges):
        min_col, min_row, max_col, max_row = merged_range.bounds
        top_val = ws.cell(row=min_row, column=min_col).value
        ws.unmerge_cells(str(merged_range))
        for r in range(min_row, max_row + 1):
            for c in range(min_col, max_col + 1):
                if ws.cell(row=r, column=c).value is None:
                    ws.cell(row=r, column=c).value = top_val

    headers = []
    for col in range(1, ws.max_column + 1):
        parts = []
        for r in header_rows:
            val = ws.cell(row=r, column=col).value
            if val is not None:
                s = " ".join(str(val).split())
                if s and (not parts or parts[-1] != s):
                    parts.append(s)
        headers.append(" > ".join(parts))

    rows = [[ws.cell(row=r, column=c).value for c in range(1, ws.max_column + 1)] for r in range(1, ws.max_row + 1)]
    wb.close()
    return headers, rows


def find_ghaziabad_row(rows: list[list]) -> list | None:
    """Return the first row where column 2 (index 1) contains 'Ghaziabad'."""
    for row in rows:
        if len(row) > 1 and isinstance(row[1], str) and "ghaziabad" in row[1].lower():
            return row
    return None


def extract_district_series(
    fname: str,
    header_rows: list[int],
    year: int,
    crime_type: str,
    source_name: str,
    source_url: str,
    legal_framework: str,
    selected_keywords: list[str] | None = None,
) -> list[dict]:
    """Extract Ghaziabad district-level crime head counts from an NCRB Excel file."""
    path = RAW_NCRB_DIR / fname
    headers, rows = unmerge_and_read(path, header_rows)
    gzb_row = find_ghaziabad_row(rows)
    if gzb_row is None:
        raise ValueError(f"Ghaziabad not found in {fname}")

    records = []
    for col_idx in range(2, len(headers)):
        head = headers[col_idx]
        val = gzb_row[col_idx]
        if val is None or head == "":
            continue
        if selected_keywords and not any(k in head.lower() for k in selected_keywords):
            continue
        parts = [p.strip() for p in head.split(">")]
        records.append({
            "year": year,
            "state": "Uttar Pradesh",
            "district": "Ghaziabad",
            "crime_reporting_unit": "Ghaziabad (District)",
            "unit_type": "District",
            "crime_head": parts[-1],
            "crime_type": crime_type,
            "crime_category": parts[0],
            "crime_count": val,
            "source_name": source_name,
            "source_url": source_url,
            "geographic_resolution": "district",
            "legal_framework": legal_framework,
        })
    return records


def extract_megacity_totals() -> list[dict]:
    """Extract 2020-2022 total IPC crimes for Ghaziabad Metropolitan City (Table 1B.1)."""
    path = RAW_NCRB_DIR / "mega_city/ncrb_2022_megacity_ipc_2020_2022.xlsx"
    _, rows = unmerge_and_read(path, [3])
    gzb_row = find_ghaziabad_row(rows)
    if gzb_row is None:
        raise ValueError("Ghaziabad not found in megacity Table 1B.1")

    url = "https://www.ncrb.gov.in/uploads/nationalcrimerecordsbureau/custom/1701924304TABLE1B1.xlsx"
    year_cols = [(2020, 2), (2021, 3), (2022, 4)]
    records = []
    for yr, col_idx in year_cols:
        records.append({
            "year": yr,
            "state": "Uttar Pradesh",
            "district": "Ghaziabad",
            "crime_reporting_unit": "Ghaziabad (Metropolitan City)",
            "unit_type": "Metropolitan City",
            "crime_head": "Total Cognizable IPC Crimes",
            "crime_type": "IPC",
            "crime_category": "Total IPC",
            "crime_count": gzb_row[col_idx],
            "source_name": "NCRB Crime in India 2022 - Table 1B.1",
            "source_url": url,
            "geographic_resolution": "metropolitan_city",
            "legal_framework": "IPC",
        })
    return records


def extract_police_stations() -> pd.DataFrame:
    """Parse Ghaziabad police station directory from official ghaziabad.nic.in HTML."""
    html = RAW_GZB_HTML.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    rows = []
    # Official Zone mapping from Police Commissionerate Ghaziabad RTI PDF (Sections 1.1 & 9)
    zone_map = {
        "Kotwali": "Zone City",
        "Vijay Nagar": "Zone City",
        "Sihani Gate": "Zone City",
        "Nand Gram": "Zone City",
        "Kavi Nagar": "Zone City",
        "Madhuban Bapudham": "Zone City",
        "Wevcity": "Zone City",
        "Crossing Republic": "Zone City",
        "Indrapuram": "Zone Trans-Hindon",
        "Khoda Makanpur": "Zone Trans-Hindon",
        "Kaushambi": "Zone Trans-Hindon",
        "Sahibabad": "Zone Trans-Hindon",
        "Link Road": "Zone Trans-Hindon",
        "Teela Mod": "Zone Trans-Hindon",
        "Shalimar Garden": "Zone Trans-Hindon",
        "Loni": "Zone Rural",
        "Tronica City": "Zone Rural",
        "Loni Border": "Zone Rural",
        "Ankur Vihar": "Zone Rural",
        "Mussoori": "Zone Rural",
        "Muradanagar": "Zone Rural",
        "Modinagar": "Zone Rural",
        "Niwadi": "Zone Rural",
        "Bhojpur": "Zone Rural",
        "Mahila Thana": "Headquarters",
    }
    for tr in table.find_all("tr")[1:]:
        cols = [td.get_text(" ", strip=True) for td in tr.find_all(["th", "td"])]
        if len(cols) >= 2 and cols[1]:
            sl = cols[0].rstrip(".")
            name = cols[1]
            rows.append({
                "station_id": f"GZB_PS_{sl.zfill(2)}",
                "station_name": name,
                "zone": zone_map.get(name, ""),
                "latitude": None,
                "longitude": None,
                "coordinate_source": "Not available in official directory",
                "jurisdiction_boundary_available": False,
                "boundary_source": "None publicly available",
                "verification_status": "Official station list (ghaziabad.nic.in/en/police/) + RTI Zone (uppolice.gov.in); no coordinates or boundary polygon",
            })
    return pd.DataFrame(rows)


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    records = []
    # 1. Megacity IPC Totals (2020-2022)
    records.extend(extract_megacity_totals())

    # 2. 2022 Districtwise IPC (selected key heads + Total Cognizable IPC)
    records.extend(extract_district_series(
        fname="2022/ncrb_2022_districtwise_ipc.xlsx",
        header_rows=[2, 3, 4, 5],
        year=2022,
        crime_type="IPC",
        source_name="NCRB Crime in India 2022 - Districtwise IPC Crimes",
        source_url="https://www.ncrb.mha.gov.in/uploads/files/1-DistrictwiseIPCCrimes20221.xlsx",
        legal_framework="IPC",
        selected_keywords=["murder (sec.302", "rape (sec.376", "robbery", "burglary", "theft (sec.", "total cognizable ipc"],
    ))

    # 3. 2022 Districtwise SLL (Total + key acts)
    records.extend(extract_district_series(
        fname="2022/ncrb_2022_districtwise_sll.xlsx",
        header_rows=[2, 3, 4],
        year=2022,
        crime_type="SLL",
        source_name="NCRB Crime in India 2022 - Districtwise SLL Crimes",
        source_url="https://www.ncrb.mha.gov.in/uploads/files/2-DistrictwiseSLLCrimes20221.xlsx",
        legal_framework="SLL",
        selected_keywords=["total cognizable sll", "protection of children from sexual", "arms act", "narcotic drugs"],
    ))

    # 4. 2022 Districtwise Crime Against Women (Total)
    records.extend(extract_district_series(
        fname="2022/ncrb_2022_districtwise_women.xlsx",
        header_rows=[2, 3, 4],
        year=2022,
        crime_type="IPC+SLL",
        source_name="NCRB Crime in India 2022 - Districtwise Crime against Women",
        source_url="https://www.ncrb.mha.gov.in/uploads/files/3-DistrictwiseCrimeagainstWomen20221.xlsx",
        legal_framework="IPC+SLL",
        selected_keywords=["total crime against women", "dowry deaths", "cruelty by husband"],
    ))

    # 5. 2021 Districtwise Cyber (Total)
    records.extend(extract_district_series(
        fname="2021/ncrb_2021_districtwise_cyber.xlsx",
        header_rows=[2, 3, 4, 5],
        year=2021,
        crime_type="Cyber (IT Act + IPC + SLL)",
        source_name="NCRB Crime in India 2021 - Districtwise Cyber Crimes",
        source_url="https://www.ncrb.gov.in/uploads/nationalcrimerecordsbureau/post/16730068309DistrictwiseCyberCrimes2021.xlsx",
        legal_framework="IT Act+IPC+SLL",
        selected_keywords=["total cyber crimes"],
    ))

    df_crime = pd.DataFrame(records)
    crime_out = PROCESSED_DIR / "ghaziabad_crime_sample.csv"
    df_crime.to_csv(crime_out, index=False)
    print(f"Saved {len(df_crime)} rows to {crime_out}")

    df_ps = extract_police_stations()
    ps_out = PROCESSED_DIR / "ghaziabad_police_stations.csv"
    df_ps.to_csv(ps_out, index=False)
    print(f"Saved {len(df_ps)} police stations to {ps_out}")


if __name__ == "__main__":
    main()
