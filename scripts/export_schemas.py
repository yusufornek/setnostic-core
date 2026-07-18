"""Export deterministic JSON Schemas for every Phase 0 public contract."""

from __future__ import annotations

import json
from pathlib import Path

from setnostic_core.contracts import (
    ArtifactManifest,
    DatasetManifest,
    Evidence,
    Finding,
    MetricResult,
    ModelCandidateResult,
    RunConfiguration,
    SchemaProposal,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIRECTORY = ROOT / "schemas"
MODELS = (
    ArtifactManifest,
    DatasetManifest,
    Evidence,
    Finding,
    MetricResult,
    ModelCandidateResult,
    RunConfiguration,
    SchemaProposal,
)


def main() -> None:
    """Write canonical, sorted, UTF-8 schema files."""
    SCHEMA_DIRECTORY.mkdir(parents=True, exist_ok=True)
    for model in MODELS:
        destination = SCHEMA_DIRECTORY / f"{model.__name__}.v1.schema.json"
        payload = json.dumps(
            model.model_json_schema(),
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        destination.write_text(f"{payload}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
