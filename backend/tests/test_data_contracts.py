"""Executable validation tests for data_contracts/ definitions, mappings, and source registry."""

import csv
import json
from pathlib import Path

from sqlalchemy import inspect

from app.database.connection import engine

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACTS_DIR = REPO_ROOT / "data_contracts"
REGISTRY_CSV = CONTRACTS_DIR / "source_registry.csv"


def _load_contracts_and_mappings():
    contracts = {}
    mappings = {}
    for path in sorted(CONTRACTS_DIR.rglob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if "contract_id" in data and "fields" in data:
            cid = data["contract_id"]
            assert cid not in contracts, f"Duplicate contract_id: {cid}"
            contracts[cid] = (path, data)
        elif "mapping_id" in data:
            mid = data["mapping_id"]
            assert mid not in mappings, f"Duplicate mapping_id: {mid}"
            mappings[mid] = (path, data)
        else:
            raise AssertionError(f"Unrecognized contract JSON structure: {path}")
    return contracts, mappings


def _load_registry():
    with REGISTRY_CSV.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {r["source_dataset_id"]: r for r in rows}


def test_contracts_parse_and_have_required_metadata():
    """Verify every canonical contract parses, has unique ID/version, and defines missingness/provenance."""
    contracts, _ = _load_contracts_and_mappings()
    assert len(contracts) >= 13

    for cid, (path, data) in contracts.items():
        assert data.get("contract_version"), f"Missing contract_version in {path}"
        assert data.get("missing_value_policy"), f"Missing missing_value_policy in {path}"
        if cid != "common_provenance_v1":
            assert data.get("canonical_destination"), f"Missing canonical_destination in {path}"
            assert data.get("geographic_resolution"), f"Missing geographic_resolution in {path}"
            assert data.get("temporal_resolution"), f"Missing temporal_resolution in {path}"
            assert data.get("provenance_requirements"), f"Missing provenance_requirements in {path}"
        for field in data["fields"]:
            assert field.get("name"), f"Field missing name in {path}"
            assert field.get("data_type"), f"Field {field.get('name')} missing data_type in {path}"
            assert isinstance(field.get("required"), bool), f"Field {field.get('name')} missing required bool in {path}"
            assert isinstance(field.get("nullable"), bool), f"Field {field.get('name')} missing nullable bool in {path}"


def test_mappings_reference_valid_contracts_registry_and_files():
    """Verify every source mapping resolves to a contract, source_registry entry, and real repo file."""
    contracts, mappings = _load_contracts_and_mappings()
    registry = _load_registry()
    assert len(mappings) >= 13

    for mid, (path, data) in mappings.items():
        cid = data["contract_id"]
        assert cid in contracts, f"{mid} references unknown contract_id {cid}"
        _, contract = contracts[cid]
        canonical_fields = {f["name"] for f in contract["fields"]}

        ds_id = data["source_dataset_id"]
        assert ds_id in registry, f"{mid} references unknown source_dataset_id {ds_id}"

        src_file = REPO_ROOT / data["source_file"]
        assert src_file.exists(), f"{mid} references missing source_file {data['source_file']}"

        assert data["database_destination"] == contract["canonical_destination"]
        for fm in data["field_mappings"]:
            assert fm["canonical_field"] in canonical_fields, (
                f"{mid}: mapped canonical_field '{fm['canonical_field']}' not in {cid}"
            )
            assert fm.get("transformation"), f"{mid}: missing transformation on {fm['source_field']}"


def test_contracts_align_with_task32_database_tables():
    """Verify every canonical_destination table exists in the live Task 3.2 PostgreSQL schema."""
    contracts, _ = _load_contracts_and_mappings()
    db_tables = set(inspect(engine).get_table_names())

    for cid, (_, data) in contracts.items():
        if cid == "common_provenance_v1":
            continue
        dest = data["canonical_destination"]
        assert dest in db_tables, f"Contract {cid} destination '{dest}' missing from database"


def test_source_registry_eligibility_and_99acres_gate():
    """Verify all registry rows have valid eligibility enums and 99acres remains gated."""
    registry = _load_registry()
    assert len(registry) == 18

    for ds_id, row in registry.items():
        assert row["scoring_eligibility"] in {"eligible", "conditional", "context_only", "ineligible"}
        assert row["ml_eligibility"] in {"yes", "conditional", "no"}
        assert row["publication_eligibility"] in {
            "public",
            "public_with_attribution",
            "gated_pending_licensing",
            "internal_only",
        }

    assert registry["99acres_asking_prices_v1"]["publication_eligibility"] == "gated_pending_licensing"
    assert registry["99acres_asking_prices_v1"]["scoring_eligibility"] == "ineligible"
    assert registry["crime_ghaziabad_historical_v1"]["scoring_eligibility"] == "context_only"
    assert registry["rbi_hpi_delhi_v1"]["scoring_eligibility"] == "context_only"
