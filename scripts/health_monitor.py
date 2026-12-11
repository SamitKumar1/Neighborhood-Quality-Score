#!/usr/bin/env python3
"""Lightweight uptime, DB readiness, latency, and publication-safety monitor.

Usage:
  python3 scripts/health_monitor.py --base-url http://127.0.0.1:8000/api/v1
"""

import argparse
import sys
import time
import urllib.error
import urllib.request
import json


def fetch_json(url: str, timeout: float = 10.0) -> tuple[int, float, dict]:
    t0 = time.perf_counter()
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return resp.status, (time.perf_counter() - t0) * 1000, body


def main() -> int:
    parser = argparse.ArgumentParser(description="NQS Lightweight Health Monitor")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000/api/v1")
    parser.add_argument("--latency-warn-ms", type=float, default=750.0)
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    checks = [
        ("health", f"{base}/health"),
        ("readiness", f"{base}/health/ready"),
        ("localities", f"{base}/localities"),
        ("score_vasundhara", f"{base}/scores/current-quality/vasundhara"),
        ("market_benchmarks", f"{base}/real-estate/market-benchmarks"),
    ]

    exit_code = 0
    for name, url in checks:
        try:
            status, ms, body = fetch_json(url)
            if status == 200 and ms > args.latency_warn_ms:
                # Re-check once to distinguish cold-start cache population from sustained latency
                status, ms, body = fetch_json(url)
            if status != 200:
                print(f"[BLOCKER] {name}: HTTP {status}")
                exit_code = 2
                continue
            if name == "readiness" and body.get("database") != "connected":
                print(f"[BLOCKER] {name}: database={body.get('database')}")
                exit_code = 2
                continue
            if name == "market_benchmarks" and body.get("locality_asking_prices_exposed") is not False:
                print("[BLOCKER] publication_boundary: locality_asking_prices_exposed is not False!")
                exit_code = 2
                continue
            if ms > args.latency_warn_ms:
                print(f"[MAJOR] {name}: {ms:.1f}ms (> {args.latency_warn_ms}ms)")
                exit_code = max(exit_code, 1)
            else:
                print(f"[OK] {name}: HTTP {status} ({ms:.1f}ms)")
        except urllib.error.HTTPError as exc:
            print(f"[BLOCKER] {name}: HTTP {exc.code}")
            exit_code = 2
        except Exception as exc:
            print(f"[BLOCKER] {name}: {exc}")
            exit_code = 2

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
