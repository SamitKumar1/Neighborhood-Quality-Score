"""Test PDF table extraction on NCRB Table 1B.1 (Mega Cities 2020-2022)
and cross-check extracted Ghaziabad values against the official Excel file.

Run from repository root:
    python3 backend/research/crime/scripts/extract_crime_pdf.py
"""

from pathlib import Path
import openpyxl
import pdfplumber


PDF_PATH = Path("backend/research/crime/data/raw/ncrb/mega_city/ncrb_2022_megacity_ipc_2020_2022.pdf")
XLSX_PATH = Path("backend/research/crime/data/raw/ncrb/mega_city/ncrb_2022_megacity_ipc_2020_2022.xlsx")


def extract_pdf_rows(pdf_path: Path) -> list[list[str]]:
    """Extract tables and fallback text lines from the PDF."""
    extracted = []
    with pdfplumber.open(pdf_path) as pdf:
        print(f"PDF pages: {len(pdf.pages)}")
        for page_num, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            print(f"Page {page_num}: pdfplumber.extract_tables() found {len(tables)} table(s)")
            for tbl in tables:
                for row in tbl:
                    cleaned = [c.replace("\n", " ").strip() if c else "" for c in row]
                    if any(cleaned):
                        extracted.append(cleaned)
            if not tables:
                text = page.extract_text() or ""
                for line in text.splitlines():
                    if "ghaziabad" in line.lower():
                        extracted.append(line.split())
    return extracted


def read_excel_ghaziabad(xlsx_path: Path) -> list:
    """Read Ghaziabad row directly from the official Excel workbook."""
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    for row in ws.iter_rows(values_only=True):
        if any(isinstance(c, str) and "ghaziabad" in c.lower() for c in row[:3]):
            wb.close()
            return [c for c in row if c is not None]
    wb.close()
    return []


def main() -> None:
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"Missing PDF: {PDF_PATH}")
    rows = extract_pdf_rows(PDF_PATH)
    print(f"Total extracted table rows: {len(rows)}")
    pdf_gzb = [r for r in rows if any("ghaziabad" in cell.lower() for cell in r)]
    print("PDF Ghaziabad row(s):")
    for r in pdf_gzb:
        print(" ", r)

    if XLSX_PATH.exists():
        xlsx_gzb = read_excel_ghaziabad(XLSX_PATH)
        print("Official Excel Ghaziabad row:")
        print(" ", xlsx_gzb)


if __name__ == "__main__":
    main()
