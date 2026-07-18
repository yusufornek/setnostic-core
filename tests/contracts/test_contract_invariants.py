"""Negative and relational invariants for every Phase 0 contract."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from setnostic_core.contracts import (
    ArtifactEntry,
    ArtifactManifest,
    ConfidenceInterval,
    Evidence,
    Finding,
    MetricResult,
    ModelCandidateResult,
    SchemaColumn,
    SchemaProposal,
)

DATASET_ID = "00000000-0000-4000-8000-000000000001"
DATASET_VERSION_ID = "00000000-0000-4000-8000-000000000002"
RUN_ID = "00000000-0000-4000-8000-000000000003"
EVIDENCE_ID = "00000000-0000-4000-8000-000000000004"
CREATED_AT = "2026-07-18T09:00:00Z"


def base(**overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "producer": "setnostic-core-test",
        "created_at": CREATED_AT,
        "correlation_id": "corr_invariant_0001",
    }
    return payload | overrides


def dataset_bound(**overrides: Any) -> dict[str, Any]:
    return base(
        dataset_id=DATASET_ID,
        dataset_version_id=DATASET_VERSION_ID,
        **overrides,
    )


def run_bound(**overrides: Any) -> dict[str, Any]:
    return dataset_bound(run_id=RUN_ID, method_version="1.0.0", **overrides)


def test_dataset_manifest_row_count_fields_are_atomic() -> None:
    from setnostic_core.contracts import DatasetManifest

    with pytest.raises(ValidationError, match="provided together"):
        DatasetManifest.model_validate(
            dataset_bound(
                media_type="text/csv",
                content_sha256="a" * 64,
                size_bytes=10,
                row_count=2,
            )
        )


def test_schema_proposal_rejects_duplicate_columns() -> None:
    column = SchemaColumn.model_validate(
        base(name="age", logical_type="integer", nullable=False, role="feature", confidence=1.0)
    )

    with pytest.raises(ValidationError, match="unique"):
        SchemaProposal.model_validate(dataset_bound(columns=[column, column]))


def evidence(**overrides: Any) -> dict[str, Any]:
    values: dict[str, Any] = {
        "evidence_id": EVIDENCE_ID,
        "scope": "dataset",
        "metric_or_test": "missing_fraction",
        "value": 0.1,
        "computation_mode": "exact",
    }
    return run_bound(**(values | overrides))


def test_exact_evidence_rejects_sample_size() -> None:
    with pytest.raises(ValidationError, match="exact evidence"):
        Evidence.model_validate(evidence(sample_size=10))


def test_sample_cannot_exceed_population() -> None:
    with pytest.raises(ValidationError, match="cannot exceed"):
        Evidence.model_validate(
            evidence(computation_mode="sampled", sample_size=11, population_size=10)
        )


def test_finding_requires_evidence_link() -> None:
    with pytest.raises(ValidationError, match="at least one"):
        Finding.model_validate(
            run_bound(
                finding_id="00000000-0000-4000-8000-000000000005",
                severity="warning",
                title_key="finding.missing",
                evidence_ids=[],
                actionable=True,
            )
        )


def test_confidence_interval_bounds_are_ordered() -> None:
    with pytest.raises(ValidationError, match="lower bound"):
        ConfidenceInterval.model_validate(
            base(level=0.95, lower=2.0, upper=1.0, method="bootstrap")
        )


def metric() -> MetricResult:
    return MetricResult.model_validate(
        run_bound(
            metric_name="accuracy", value=0.8, higher_is_better=True, computation_mode="exact"
        )
    )


def candidate(**overrides: Any) -> dict[str, Any]:
    values: dict[str, Any] = {
        "candidate_id": "00000000-0000-4000-8000-000000000006",
        "model_family": "baseline",
        "status": "succeeded",
        "metrics": [metric()],
        "fit_duration_ms": 5,
    }
    return run_bound(**(values | overrides))


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (candidate(metrics=[]), "must include metrics"),
        (candidate(failure_code="unexpected"), "cannot include failure_code"),
        (candidate(status="failed", metrics=[], failure_code=None), "must include failure_code"),
    ],
)
def test_candidate_status_payload_is_consistent(payload: dict[str, Any], message: str) -> None:
    with pytest.raises(ValidationError, match=message):
        ModelCandidateResult.model_validate(payload)


def artifact(path: str = "models/baseline.json", *, suffix: int = 7) -> ArtifactEntry:
    return ArtifactEntry.model_validate(
        base(
            artifact_id=f"00000000-0000-4000-8000-{suffix:012d}",
            kind="model-metadata",
            logical_path=path,
            content_type="application/json",
            content_sha256="b" * 64,
            size_bytes=42,
        )
    )


@pytest.mark.parametrize("path", ["/etc/passwd", "models/../secret", "\\server\\secret"])
def test_artifact_path_is_relative_and_traversal_free(path: str) -> None:
    with pytest.raises(ValidationError, match="traversal-free"):
        artifact(path)


@pytest.mark.parametrize(
    "artifacts",
    [
        [artifact(), artifact()],
        [artifact(suffix=7), artifact(suffix=8)],
    ],
)
def test_artifact_manifest_rejects_duplicate_id_or_path(
    artifacts: list[ArtifactEntry],
) -> None:
    with pytest.raises(ValidationError, match="must be unique"):
        ArtifactManifest.model_validate(run_bound(artifacts=artifacts))
