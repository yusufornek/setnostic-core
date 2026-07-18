"""Public Setnostic Core package."""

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

__all__ = [
    "ArtifactManifest",
    "DatasetManifest",
    "Evidence",
    "Finding",
    "MetricResult",
    "ModelCandidateResult",
    "RunConfiguration",
    "SchemaProposal",
]

__version__ = "0.1.0"
