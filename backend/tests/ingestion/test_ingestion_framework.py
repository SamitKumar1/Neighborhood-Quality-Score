"""Unit tests for ingestion readers, normalizers, validators, and error handling."""

from datetime import date
from pathlib import Path

import pytest

from app.ingestion.normalizers.normalizers import (
    clean_null,
    make_point_wkt,
    parse_date,
    parse_timestamp,
    slugify,
    to_float,
    to_int,
)
from app.ingestion.readers.readers import read_csv_records, read_geojson_records
from app.ingestion.validators.validators import (
    deduplicate_by_key,
    validate_lat_lon,
    validate_non_negative,
    validate_quarter,
    validate_wkt_geometry,
)


def test_missing_file_raises_file_not_found(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        read_csv_records(tmp_path / "does_not_exist.csv")


def test_invalid_geojson_raises_value_error(tmp_path: Path):
    bad = tmp_path / "bad.geojson"
    bad.write_text('{"type": "Point", "coordinates": [77.3, 28.6]}', encoding="utf-8")
    with pytest.raises(ValueError):
        read_geojson_records(bad)


def test_clean_null_preserves_zero_and_nullifies_na():
    assert clean_null("") is None
    assert clean_null("NA") is None
    assert clean_null("Pending sanction") is None
    assert clean_null(float("nan")) is None
    assert to_float("0") == 0.0
    assert to_float("NA") is None
    assert to_int("12") == 12
    assert to_int("") is None


def test_date_and_timestamp_parsing():
    assert parse_date("2026-11-12") == date(2026, 11, 12)
    assert parse_date("12-11-2026") == date(2026, 11, 12)
    dt = parse_timestamp("2026-11-12 00:00:00")
    assert dt is not None and dt.utcoffset().total_seconds() == 5 * 3600 + 1800
    assert slugify("Pratap Vihar") == "pratap-vihar"


def test_validators_and_deduplication():
    assert validate_lat_lon(28.66, 77.37) is None
    assert validate_lat_lon(95.0, 77.37) is not None
    assert validate_lat_lon(None, 77.37) is not None
    assert validate_non_negative(None, "pm25", allow_null=True) is None
    assert validate_non_negative(-1.0, "pm25") is not None
    assert validate_quarter("2026-Q4") is None
    assert validate_quarter("2026-Q5") is not None
    assert validate_wkt_geometry(make_point_wkt(77.37, 28.66)) is None
    assert validate_wkt_geometry("") is not None

    unique, collapsed = deduplicate_by_key(
        [{"id": "a", "v": 1}, {"id": "a", "v": 1}, {"id": "b", "v": 2}],
        lambda r: r["id"],
    )
    assert len(unique) == 2
    assert collapsed == 1
