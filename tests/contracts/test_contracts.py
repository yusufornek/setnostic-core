"""Contract compatibility and malformed-input tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from setnostic_core.contracts import DatasetManifest, Evidence

ROOT = Path(__file__).resolve().parents[2]


def load_manifest_example() -> dict[str, object]:
    return cast(
        "dict[str, object]",
        json.loads(
            (ROOT / "examples/contracts/dataset-manifest.v1.json").read_text(encoding="utf-8")
        ),
    )


def test_dataset_manifest_round_trip() -> None:
    manifest = DatasetManifest.model_validate(load_manifest_example())

    assert DatasetManifest.model_validate_json(manifest.model_dump_json()) == manifest
    assert manifest.row_count_mode == "exact"


def test_generated_schema_accepts_golden_example() -> None:
    schema = DatasetManifest.model_json_schema()

    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(load_manifest_example())


@pytest.mark.parametrize("version", ["2.0.0", "1", "v1.0.0"])
def test_unknown_or_malformed_contract_version_is_rejected(version: str) -> None:
    payload = load_manifest_example() | {"contract_version": version}

    with pytest.raises(ValidationError):
        DatasetManifest.model_validate(payload)


def test_unknown_field_is_rejected() -> None:
    payload = load_manifest_example() | {"workspace_id": "must-not-enter-core"}

    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        DatasetManifest.model_validate(payload)


def test_naive_timestamp_is_rejected() -> None:
    payload = load_manifest_example() | {"created_at": "2026-07-18T09:00:00"}

    with pytest.raises(ValidationError, match="UTC offset"):
        DatasetManifest.model_validate(payload)


def test_sampled_evidence_requires_sample_size() -> None:
    common = {
        "contract_name": "Evidence",
        "contract_version": "1.0.0",
        "producer": "setnostic-core-test",
        "created_at": "2026-07-18T09:00:00Z",
        "correlation_id": "corr_example_0002",
        "dataset_id": "00000000-0000-4000-8000-000000000001",
        "dataset_version_id": "00000000-0000-4000-8000-000000000002",
        "run_id": "00000000-0000-4000-8000-000000000003",
        "method_version": "1.0.0",
        "evidence_id": "00000000-0000-4000-8000-000000000004",
        "scope": "dataset",
        "metric_or_test": "missing_fraction",
        "value": 0.1,
        "computation_mode": "sampled",
        "population_size": 1000,
    }

    with pytest.raises(ValidationError, match="sample_size"):
        Evidence.model_validate(common)

    evidence = Evidence.model_validate(common | {"sample_size": 100})
    assert evidence.sample_size == 100
