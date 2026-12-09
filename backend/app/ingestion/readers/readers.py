"""Reusable file readers for CSV, JSON, GeoJSON, and Task 3.3 contracts/mappings."""

import csv
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
CONTRACTS_DIR = REPO_ROOT / "data_contracts"


def verify_readable_file(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"Input path does not exist: {path}")
    if not path.is_file():
        raise ValueError(f"Input path is not a file: {path}")
    return path


def read_csv_records(path: Path) -> list[dict[str, str]]:
    """Read CSV file preserving raw string values."""
    verify_readable_file(path)
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))


def read_json_records(path: Path) -> Any:
    """Read JSON file."""
    verify_readable_file(path)
    return json.loads(path.read_text(encoding="utf-8"))


def read_geojson_records(path: Path) -> list[dict[str, Any]]:
    """Read GeoJSON FeatureCollection features."""
    data = read_json_records(path)
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        raise ValueError(f"Expected GeoJSON FeatureCollection in {path}")
    return list(data.get("features", []))


def load_contract(relative_path: str) -> dict[str, Any]:
    return read_json_records(CONTRACTS_DIR / relative_path)


def load_mapping(relative_path: str) -> dict[str, Any]:
    return read_json_records(CONTRACTS_DIR / relative_path)
