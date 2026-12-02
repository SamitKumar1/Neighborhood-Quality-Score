"""Inspect downloaded NCRB Excel workbooks.

Lists sheets, detects multi-row headers, checks data types, missing values,
duplicates, reporting year, and how Ghaziabad is represented.

Run from repository root:
    python3 backend/research/crime/scripts/inspect_ncrb_excel.py
"""

from pathlib import Path
import openpyxl
import pandas as pd


RAW_NCRB_DIR = Path("backend/research/crime/data/raw/ncrb")


def summarize_workbook(xlsx_path: Path) -> None:
    """Print structural and data-quality summary for an NCRB Excel file."""
    print("=" * 80)
    print(f"FILE: {xlsx_path.name}")
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    print(f"Sheets: {wb.sheetnames}")

    ws = wb[wb.sheetnames[0]]
    preview_rows = []
    ghaziabad_rows = []
    current_state = None
    total_rows = 0

    for idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
        total_rows = idx
        if idx <= 8:
            preview_rows.append((idx, [c for c in row[:8]]))
        first_two = " ".join(str(c) for c in row[:2] if c is not None)
        if first_two.lower().startswith("state:") or "uttar pradesh" in first_two.lower():
            current_state = first_two
        if "ghaziabad" in first_two.lower():
            ghaziabad_rows.append((idx, current_state, [c for c in row[:8]]))

    wb.close()

    print(f"Total rows in primary sheet ({wb.sheetnames[0]}): {total_rows}")
    print("Title / Header preview (first 6 rows, first 6 cols):")
    for idx, r in preview_rows[:6]:
        print(f"  Row {idx}: {r[:6]}")

    # Load as DataFrame to inspect columns, dtypes, nulls, and duplicates
    df = pd.read_excel(xlsx_path, sheet_name=0)
    print(f"Raw DataFrame shape: {df.shape}")
    print(f"Columns (first 8): {list(df.columns[:8])}")
    print(f"Data types (value_counts): {df.dtypes.value_counts().to_dict()}")
    null_cols = int((df.isnull().sum() > 0).sum())
    dup_rows = int(df.duplicated().sum())
    print(f"Columns with missing values: {null_cols}/{df.shape[1]} | Exact duplicate rows: {dup_rows}")

    print(f"Ghaziabad matches: {len(ghaziabad_rows)}")
    for row_idx, state_ctx, sample in ghaziabad_rows:
        unit_type = "Metropolitan City (19 Mega Cities)" if "megacity" in xlsx_path.name else "District"
        print(f"  Row {row_idx} | Context: {state_ctx!r} | Unit type: {unit_type} | Sample: {sample[:6]}")


def main() -> None:
    if not RAW_NCRB_DIR.exists():
        raise FileNotFoundError(f"Directory not found: {RAW_NCRB_DIR}")
    xlsx_files = sorted(RAW_NCRB_DIR.rglob("*.xlsx"))
    if not xlsx_files:
        print(f"No .xlsx files found in {RAW_NCRB_DIR}")
        return
    for path in xlsx_files:
        summarize_workbook(path)


if __name__ == "__main__":
    main()
