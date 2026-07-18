"""Phase 0 public boundary contracts.

These models describe evidence and artefacts. They intentionally contain no HTTP,
database, tenancy, identity, provider, or UI concerns.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, model_validator

from setnostic_core.contracts._base import (
    ContractModel,
    DatasetBoundContract,
    NonEmptyString,
    RunBoundContract,
    SemanticVersion,
    Sha256Digest,
)


class ComputationMode(StrEnum):
    """How completely a result represents its declared population."""

    EXACT = "exact"
    SAMPLED = "sampled"
    APPROXIMATE = "approximate"


class ProblemType(StrEnum):
    CLASSIFICATION = "classification"
    REGRESSION = "regression"


class RunMode(StrEnum):
    QUICK = "quick"
    BALANCED = "balanced"


class Severity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class CandidateStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


JsonScalar = str | int | float | bool | None
JsonPayload = JsonScalar | list[JsonScalar] | dict[str, JsonScalar]


class DatasetManifest(DatasetBoundContract):
    """Content-addressed identity and bounded shape of one dataset version."""

    contract_name: Literal["DatasetManifest"] = "DatasetManifest"
    contract_version: SemanticVersion = "1.0.0"
    media_type: NonEmptyString
    content_sha256: Sha256Digest
    size_bytes: Annotated[int, Field(ge=0)]
    row_count: Annotated[int | None, Field(ge=0)] = None
    column_count: Annotated[int | None, Field(ge=0)] = None
    row_count_mode: ComputationMode | None = None

    @model_validator(mode="after")
    def require_row_count_mode(self) -> DatasetManifest:
        if (self.row_count is None) != (self.row_count_mode is None):
            raise ValueError("row_count and row_count_mode must be provided together")
        return self


class SchemaColumn(ContractModel):
    """One proposed column interpretation with explicit uncertainty."""

    contract_name: Literal["SchemaColumn"] = "SchemaColumn"
    contract_version: SemanticVersion = "1.0.0"
    name: NonEmptyString
    logical_type: NonEmptyString
    nullable: bool
    role: Literal["feature", "target", "identifier", "ignored", "unknown"]
    confidence: Annotated[float, Field(ge=0.0, le=1.0)]
    evidence_ids: tuple[UUID, ...] = ()


class SchemaProposal(DatasetBoundContract):
    """Reviewable, non-authoritative schema proposal."""

    contract_name: Literal["SchemaProposal"] = "SchemaProposal"
    contract_version: SemanticVersion = "1.0.0"
    columns: tuple[SchemaColumn, ...]
    requires_user_confirmation: bool = True

    @model_validator(mode="after")
    def require_unique_columns(self) -> SchemaProposal:
        names = [column.name for column in self.columns]
        if len(names) != len(set(names)):
            raise ValueError("column names must be unique")
        return self


class Evidence(RunBoundContract):
    """One deterministic result with scope and limitations."""

    contract_name: Literal["Evidence"] = "Evidence"
    contract_version: SemanticVersion = "1.0.0"
    evidence_id: UUID
    scope: NonEmptyString
    metric_or_test: NonEmptyString
    value: JsonPayload
    computation_mode: ComputationMode
    sample_size: Annotated[int | None, Field(gt=0)] = None
    population_size: Annotated[int | None, Field(gt=0)] = None
    assumptions: tuple[NonEmptyString, ...] = ()
    limitations: tuple[NonEmptyString, ...] = ()

    @model_validator(mode="after")
    def validate_sampling_semantics(self) -> Evidence:
        if self.computation_mode is ComputationMode.EXACT and self.sample_size is not None:
            raise ValueError("exact evidence must not declare sample_size")
        if self.computation_mode is ComputationMode.SAMPLED and self.sample_size is None:
            raise ValueError("sampled evidence must declare sample_size")
        if (
            self.sample_size is not None
            and self.population_size is not None
            and self.sample_size > self.population_size
        ):
            raise ValueError("sample_size cannot exceed population_size")
        return self


class Finding(RunBoundContract):
    """A conclusion that remains linked to its deterministic evidence."""

    contract_name: Literal["Finding"] = "Finding"
    contract_version: SemanticVersion = "1.0.0"
    finding_id: UUID
    severity: Severity
    title_key: NonEmptyString
    evidence_ids: tuple[UUID, ...]
    actionable: bool
    limitations: tuple[NonEmptyString, ...] = ()

    @model_validator(mode="after")
    def require_evidence(self) -> Finding:
        if not self.evidence_ids:
            raise ValueError("a finding must reference at least one evidence item")
        return self


class RunConfiguration(DatasetBoundContract):
    """Frozen scientific inputs needed to reproduce one bounded run."""

    contract_name: Literal["RunConfiguration"] = "RunConfiguration"
    contract_version: SemanticVersion = "1.0.0"
    run_id: UUID
    problem_type: ProblemType
    target_column: NonEmptyString
    mode: RunMode
    random_seed: Annotated[int, Field(ge=0, le=4_294_967_295)]
    holdout_fraction: Annotated[float, Field(gt=0.0, lt=0.5)]
    time_budget_seconds: Annotated[int, Field(gt=0, le=86_400)]


class ConfidenceInterval(ContractModel):
    contract_name: Literal["ConfidenceInterval"] = "ConfidenceInterval"
    contract_version: SemanticVersion = "1.0.0"
    level: Annotated[float, Field(gt=0.0, lt=1.0)]
    lower: float
    upper: float
    method: NonEmptyString

    @model_validator(mode="after")
    def ordered_bounds(self) -> ConfidenceInterval:
        if self.lower > self.upper:
            raise ValueError("confidence interval lower bound exceeds upper bound")
        return self


class MetricResult(RunBoundContract):
    """A versioned metric value with direction and optional uncertainty."""

    contract_name: Literal["MetricResult"] = "MetricResult"
    contract_version: SemanticVersion = "1.0.0"
    metric_name: NonEmptyString
    value: float
    higher_is_better: bool
    computation_mode: ComputationMode
    confidence_interval: ConfidenceInterval | None = None


class ModelCandidateResult(RunBoundContract):
    """Comparable outcome for one model family/configuration."""

    contract_name: Literal["ModelCandidateResult"] = "ModelCandidateResult"
    contract_version: SemanticVersion = "1.0.0"
    candidate_id: UUID
    model_family: NonEmptyString
    status: CandidateStatus
    metrics: tuple[MetricResult, ...] = ()
    fit_duration_ms: Annotated[int, Field(ge=0)]
    failure_code: NonEmptyString | None = None

    @model_validator(mode="after")
    def validate_status_payload(self) -> ModelCandidateResult:
        if self.status is CandidateStatus.SUCCEEDED and not self.metrics:
            raise ValueError("a succeeded candidate must include metrics")
        if self.status is CandidateStatus.SUCCEEDED and self.failure_code is not None:
            raise ValueError("a succeeded candidate cannot include failure_code")
        if self.status is CandidateStatus.FAILED and self.failure_code is None:
            raise ValueError("a failed candidate must include failure_code")
        return self


class ArtifactEntry(ContractModel):
    contract_name: Literal["ArtifactEntry"] = "ArtifactEntry"
    contract_version: SemanticVersion = "1.0.0"
    artifact_id: UUID
    kind: NonEmptyString
    logical_path: Annotated[str, Field(min_length=1, max_length=1024)]
    content_type: NonEmptyString
    content_sha256: Sha256Digest
    size_bytes: Annotated[int, Field(ge=0)]

    @model_validator(mode="after")
    def reject_unsafe_path(self) -> ArtifactEntry:
        parts = self.logical_path.split("/")
        if self.logical_path.startswith(("/", "\\")) or ".." in parts:
            raise ValueError("logical_path must be relative and traversal-free")
        return self


class ArtifactManifest(RunBoundContract):
    """Content-addressed list of run outputs, independent of storage provider."""

    contract_name: Literal["ArtifactManifest"] = "ArtifactManifest"
    contract_version: SemanticVersion = "1.0.0"
    artifacts: tuple[ArtifactEntry, ...]

    @model_validator(mode="after")
    def require_unique_artifacts(self) -> ArtifactManifest:
        identifiers = [artifact.artifact_id for artifact in self.artifacts]
        paths = [artifact.logical_path for artifact in self.artifacts]
        if len(identifiers) != len(set(identifiers)) or len(paths) != len(set(paths)):
            raise ValueError("artifact identifiers and logical paths must be unique")
        return self
