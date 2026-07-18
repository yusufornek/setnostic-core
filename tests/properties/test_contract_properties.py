"""Property checks for contract boundary invariants."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from setnostic_core.contracts import DatasetManifest


@given(st.integers(min_value=-10_000, max_value=-1))
def test_negative_file_sizes_are_always_rejected(size_bytes: int) -> None:
    try:
        DatasetManifest.model_validate(
            {
                "producer": "property-test",
                "created_at": "2026-07-18T09:00:00Z",
                "correlation_id": "corr_property_0001",
                "dataset_id": "00000000-0000-4000-8000-000000000001",
                "dataset_version_id": "00000000-0000-4000-8000-000000000002",
                "media_type": "text/csv",
                "content_sha256": "a" * 64,
                "size_bytes": size_bytes,
            }
        )
    except ValidationError:
        return
    raise AssertionError("negative size_bytes was accepted")
