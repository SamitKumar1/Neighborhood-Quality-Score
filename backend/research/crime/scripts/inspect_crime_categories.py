"""Inspect crime categories and crime heads across downloaded NCRB Excel files.

Resolves NCRB's multi-row merged headers so each column index maps to a
readable crime-head path.

Run from repository root:
    python3 backend/research/crime/scripts/inspect_crime_categories.py
"""

from pathlib import Path
import openpyxl


RAW_NCRB_DIR = Path("backend/research/crime/data/raw/ncrb")


def resolve_headers(xlsx_path: Path, header_rows: list[int]) -> list[str]:
    """Forward-fill merged header rows and join non-empty levels with ' > '."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=False, data_only=True)
    ws = wb[wb.sheetnames[0]]

    # Unmerge cells and propagate top-left values so multi-row headers align
    for merged_range in list(ws.merged_cells.ranges):
        min_col, min_row, max_col, max_row = merged_range.bounds
        top_val = ws.cell(row=min_row, column=min_col).value
        ws.unmerge_cells(str(merged_range))
        for r in range(min_row, max_row + 1):
            for c in range(min_col, max_col + 1):
                if ws.cell(row=r, column=c).value is None:
                    ws.cell(row=r, column=c).value = top_val

    max_col = ws.max_column
    resolved = []
    for col in range(1, max_col + 1):
        parts = []
        for r in header_rows:
            val = ws.cell(row=r, column=col).value
            if val is not None:
                s = " ".join(str(val).split())
                if s and (not parts or parts[-1] != s):
                    parts.append(s)
        resolved.append(" > ".join(parts))

    wb.close()
    return resolved


def main() -> None:
    configs = [
        ("2022/ncrb_2022_districtwise_ipc.xlsx", [2, 3, 4, 5]),
        ("2022/ncrb_2022_districtwise_sll.xlsx", [2, 3, 4]),
        ("2022/ncrb_2022_districtwise_women.xlsx", [2, 3, 4]),
        ("2022/ncrb_2022_districtwise_children.xlsx", [2, 3, 4]),
        ("2021/ncrb_2021_districtwise_cyber.xlsx", [2, 3, 4, 5]),
    ]

    for fname, hrows in configs:
        path = RAW_NCRB_DIR / fname
        if not path.exists():
            print(f"SKIP missing: {path}")
            continue
        headers = resolve_headers(path, hrows)
        print("=" * 80)
        print(f"FILE: {fname} | Total columns: {len(headers)}")
        for idx, h in enumerate(headers[:20], start=1):
            print(f"  Col {idx:3d}: {h}")
        if len(headers) > 20:
            print(f"  ... ({len(headers) - 20} more columns; showing last 5):")
            for idx, h in enumerate(headers[-5:], start=len(headers) - 4):
                print(f"  Col {idx:3d}: {h}")


if __name__ == "__main__":
    main()
