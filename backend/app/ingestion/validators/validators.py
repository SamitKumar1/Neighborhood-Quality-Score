"""Shared validation utilities aligned with data_contracts/validation_rules.md."""

import re
from typing import Any

from shapely import wkt as shapely_wkt

_QUARTER_RE = re.compile(r"^\d{4}-Q[1-4]$")


def validate_lat_lon(lat: float | None, lon: float | None) -> str | None:
    if lat is None or lon is None:
        return "GEO-01: Missing latitude or longitude"
    if not (-90.0 <= lat <= 90.0):
        return f"GEO-01: Latitude {lat} out of [-90, 90]"
    if not (-180.0 <= lon <= 180.0):
        return f"GEO-01: Longitude {lon} out of [-180, 180]"
    return None


def validate_non_negative(value: float | int | None, field_name: str, allow_null: bool = True) -> str | None:
    if value is None:
        return None if allow_null else f"GEN-02: Required {field_name} is NULL"
    if value < 0:
        return f"VAL-01: Negative {field_name}={value}"
    return None


def validate_quarter(quarter: str | None) -> str | None:
    if not quarter or not _QUARTER_RE.match(quarter):
        return f"TMP-01: Invalid quarter format '{quarter}'"
    return None


def validate_wkt_geometry(wkt_str: str | None) -> str | None:
    if not wkt_str:
        return "GEO-02: Missing geometry"
    try:
        geom = shapely_wkt.loads(wkt_str)
        if geom.is_empty or not geom.is_valid:
            return "GEO-02: Invalid or empty geometry"
    except Exception as exc:
        return f"GEO-02: Geometry parse error: {exc}"
    return None


def deduplicate_by_key(records: list[dict[str, Any]], key_fn) -> tuple[list[dict[str, Any]], int]:
    """Collapse exact duplicate natural keys within a single batch, keeping first."""
    seen = set()
    unique = []
    collapsed = 0
    for rec in records:
        k = key_fn(rec)
        if k in seen:
            collapsed += 1
            continue
        seen.add(k)
        unique.append(rec)
    return unique, collapsed
