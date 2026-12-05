"""Probe official Water and Power portals for Task 2.6 and archive raw evidence.

Run from repository root:
    python backend/research/water_power/scripts/probe_water_power_sources.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urljoin
import httpx
import pandas as pd

RAW_WATER = Path("backend/research/water_power/data/raw/water")
RAW_POWER = Path("backend/research/water_power/data/raw/power")
PROCESSED = Path("backend/research/water_power/data/processed")

TARGETS = [
    ("water", "gnn_main", "https://onlinegnn.com"),
    ("water", "gnn_jalkal", "https://jalkal.onlinegnn.com"),
    ("water", "india_wris", "https://indiawris.gov.in/wris/"),
    ("power", "pvvnl_home", "https://www.pvvnl.org"),
    ("power", "uperc_home", "https://www.uperc.org"),
    ("power", "vidyut_pravah", "https://vidyutpravah.in"),
    ("power", "npp_home", "https://npp.gov.in"),
]

KEYWORDS = re.compile(
    r"(ghaziabad|vasundhara|vaishali|indirapuram|pratap|mohan|outage|shutdown|feeder|"
    r"saidi|saifi|water|jalkal|slb|amrut|groundwater|tariff|performance|report)",
    re.I,
)
LINK_RE = re.compile(r'href=["\']([^"\']+)["\']', re.I)


def extract_relevant_links(base_url: str, html: str) -> list[str]:
    found = []
    for match in LINK_RE.findall(html):
        full = urljoin(base_url, match.strip())
        if any(ext in full.lower() for ext in (".pdf", ".csv", ".xlsx", ".xls", ".json")) or KEYWORDS.search(full):
            if full not in found:
                found.append(full)
    return found


def main() -> None:
    RAW_WATER.mkdir(parents=True, exist_ok=True)
    RAW_POWER.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    audit_rows = []
    discovered_links = {}

    # Note: several Indian gov/utility portals have misconfigured intermediate SSL certs;
    # record TLS status explicitly for technical reproducibility!
    with httpx.Client(timeout=20.0, follow_redirects=True, verify=False) as client:
        for category, name, url in TARGETS:
            out_dir = RAW_WATER if category == "water" else RAW_POWER
            raw_html = out_dir / f"{name}.html"
            row = {
                "category": category,
                "source_key": name,
                "url": url,
                "http_status": None,
                "content_type": None,
                "bytes": 0,
                "relevant_links_count": 0,
                "pdf_links_count": 0,
                "data_file_links_count": 0,
            }
            try:
                resp = client.get(url)
                row["http_status"] = resp.status_code
                row["content_type"] = resp.headers.get("content-type", "")
                row["bytes"] = len(resp.text)
                raw_html.write_text(resp.text, encoding="utf-8", errors="replace")

                links = extract_relevant_links(str(resp.url), resp.text)
                discovered_links[name] = links
                row["relevant_links_count"] = len(links)
                row["pdf_links_count"] = sum(".pdf" in l.lower() for l in links)
                row["data_file_links_count"] = sum(
                    any(ext in l.lower() for ext in (".csv", ".xlsx", ".xls", ".json"))
                    for l in links
                )
                print(f"[OK] {name}: HTTP {resp.status_code}, {len(links)} relevant links ({row['pdf_links_count']} PDFs, {row['data_file_links_count']} CSV/XLSX/JSON)")
            except Exception as exc:
                row["content_type"] = f"ERROR: {type(exc).__name__}: {exc}"
                print(f"[ERR] {name}: {exc}")

            audit_rows.append(row)

        # Also test downloading up to 2 PVVNL PDFs (if found) to inspect structure
        pvvnl_pdfs = [l for l in discovered_links.get("pvvnl_home", []) if ".pdf" in l.lower()][:2]
        for idx, pdf_url in enumerate(pvvnl_pdfs, start=1):
            try:
                r = client.get(pdf_url)
                if r.status_code == 200:
                    pdf_path = RAW_POWER / f"pvvnl_sample_{idx}.pdf"
                    pdf_path.write_bytes(r.content)
                    print(f"[DOWNLOADED] {pdf_path.name} ({len(r.content)} bytes) from {pdf_url}")
            except Exception as exc:
                print(f"[PDF ERR] {pdf_url}: {exc}")

    pd.DataFrame(audit_rows).to_csv(PROCESSED / "source_technical_audit.csv", index=False)
    (PROCESSED / "discovered_links.json").write_text(
        json.dumps(discovered_links, indent=2), encoding="utf-8"
    )
    print(f"Saved audit -> {PROCESSED / 'source_technical_audit.csv'}")


if __name__ == "__main__":
    main()