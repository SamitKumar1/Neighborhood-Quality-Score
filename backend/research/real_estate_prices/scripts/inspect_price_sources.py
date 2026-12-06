"""Reproducible Technical Probe for Historical Real-Estate Price Sources (Task 2.8).

Polite single-GET inspection of:
  - 99acres price trends
  - Magicbricks locality / PropIndex
  - Housing.com price trends
  - UP Circle Rates (ghaziabad.nic.in, igrsup.gov.in)
  - NHB RESIDEX (residex.nhbonline.org.in)
  - RBI HPI (data.rbi.org.in / rbi.org.in)

Records HTTP status, Content-Type, response bytes, and whether CAPTCHA/WAF/JS-shell
or downloadable data files are present. Does NOT bypass CAPTCHA or auth walls.

Run from repository root:
  backend/venv/bin/python backend/research/real_estate_prices/scripts/inspect_price_sources.py
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
import certifi
import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "backend" / "research" / "real_estate_prices"
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-IN,en;q=0.9",
}

TARGETS = [
    ("99acres", "99acres_indirapuram_trends", "https://www.99acres.com/property-rates-and-price-trends-in-indirapuram-ghaziabad-prffid"),
    ("99acres", "99acres_vasundhara_trends", "https://www.99acres.com/property-rates-and-price-trends-in-vasundhara-ghaziabad-prffid"),
    ("magicbricks", "mb_indirapuram", "https://www.magicbricks.com/Property-Rates-Trends/ALL-RESIDENTIAL-rates-in-Indirapuram-Ghaziabad"),
    ("magicbricks", "mb_propindex", "https://property.magicbricks.com/microsite/research-insights/"),
    ("housing_com", "housing_indirapuram", "https://housing.com/price-trends/property-rates-for-buy-in-indirapuram_ghaziabad-P2k9i1n5l2z2k8x6"),
    ("up_circle_rates", "ghaziabad_nic_circle_rate", "https://ghaziabad.nic.in/circle-rate/"),
    ("up_circle_rates", "igrsup_home", "https://igrsup.gov.in/"),
    ("nhb_residex", "nhb_residex_home", "https://residex.nhbonline.org.in/"),
    ("rbi_hpi", "rbi_dbie_home", "https://data.rbi.org.in/DBIE/"),
]


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    probe_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []

    for folder, key, url in TARGETS:
        out_dir = RAW_DIR / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        status = None
        ctype = ""
        nbytes = 0
        notes = []
        pdf_links = 0
        data_links = 0

        try:
            resp = requests.get(url, headers=HEADERS, timeout=20, verify=certifi.where())
            status = resp.status_code
            ctype = resp.headers.get("Content-Type", "")
            nbytes = len(resp.content)
            text = resp.text

            (out_dir / f"{key}.html").write_text(text, encoding="utf-8", errors="ignore")

            low = text.lower()
            if "captcha" in low or "recaptcha" in low:
                notes.append("captcha_detected")
            if "cloudflare" in low or "cf-ray" in str(resp.headers).lower():
                notes.append("cloudflare_waf")
            if "akamai" in low or "access denied" in low:
                notes.append("waf_or_access_denied")
            if "__next_data__" in low or "window.__initial_state__" in low:
                notes.append("ssr_json_state_present")
            if nbytes < 10000 and ("<div id=\"root\"" in low or "<app-root" in low or "enable javascript" in low):
                notes.append("js_spa_shell")

            pdf_links = len(re.findall(r'href=["\'][^"\']+\.pdf', low))
            data_links = len(re.findall(r'href=["\'][^"\']+\.(?:csv|xlsx|xls|json)', low))
        except Exception as exc:
            notes.append(f"error:{type(exc).__name__}")

        rows.append({
            "source_group": folder,
            "target_key": key,
            "url": url,
            "retrieved_at_utc": probe_ts,
            "http_status": status,
            "content_type": ctype,
            "bytes": nbytes,
            "pdf_links": pdf_links,
            "data_file_links": data_links,
            "technical_flags": ";".join(notes) if notes else "none",
        })
        print(f"[{folder}] {key}: HTTP={status} bytes={nbytes} flags={rows[-1]['technical_flags']}")

    df = pd.DataFrame(rows)
    out_csv = PROCESSED_DIR / "source_probe_summary.csv"
    df.to_csv(out_csv, index=False)
    print(f"\nSaved probe summary to {out_csv}")


if __name__ == "__main__":
    main()
