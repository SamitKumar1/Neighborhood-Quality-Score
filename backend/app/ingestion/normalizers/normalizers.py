"""Canonical normalization helpers preserving NULLs and explicit types/geometries."""

from datetime import date, datetime, timedelta, timezone
import math
from typing import Any

from shapely.geometry import shape

IST = timezone(timedelta(hours=5, minutes=30))
_NULL_TOKENS = {"", "na", "n/a", "nan", "null", "none", "pending sanction", "-"}


def clean_null(value: Any) -> Any:
    """Convert blank, NA, NaN, and null-like tokens to None; never coerce to 0."""
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.lower() in _NULL_TOKENS:
            return None
        return stripped
    return value


def to_float(value: Any) -> float | None:
    v = clean_null(value)
    if v is None:
        return None
    return float(v)


def to_int(value: Any) -> int | None:
    v = clean_null(value)
    if v is None:
        return None
    return int(float(v))


def parse_date(value: Any) -> date | None:
    v = clean_null(value)
    if v is None:
        return None
    if isinstance(v, date) and not isinstance(v, datetime):
        return v
    s = str(v)
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date format: {s}")


def parse_timestamp(value: Any, default_tz: timezone = IST) -> datetime | None:
    v = clean_null(value)
    if v is None:
        return None
    if isinstance(v, datetime):
        return v if v.tzinfo else v.replace(tzinfo=default_tz)
    s = str(v)
    for fmt in ("%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=default_tz)
        except ValueError:
            continue
    dt = datetime.fromisoformat(s)
    return dt if dt.tzinfo else dt.replace(tzinfo=default_tz)


def make_point_wkt(lon: float, lat: float) -> str:
    return f"POINT({lon} {lat})"


def geojson_geom_to_wkt(geom_dict: dict[str, Any]) -> str:
    geom = shape(geom_dict)
    if not geom.is_valid:
        geom = geom.buffer(0)
    if geom.is_empty or not geom.is_valid:
        raise ValueError("Invalid or empty geometry")
    return geom.wkt


def slugify(text: str) -> str:
    return text.strip().lower().replace(" ", "-")
