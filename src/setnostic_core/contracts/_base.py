"""Shared primitives for versioned, transport-neutral contracts."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Annotated, ClassVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

SEMVER_PATTERN = r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$"
SHA256_PATTERN = r"^[a-f0-9]{64}$"
CORRELATION_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$"

SemanticVersion = Annotated[str, Field(pattern=SEMVER_PATTERN)]
Sha256Digest = Annotated[str, Field(pattern=SHA256_PATTERN)]
CorrelationId = Annotated[str, Field(pattern=CORRELATION_PATTERN)]
NonEmptyString = Annotated[str, Field(min_length=1, max_length=255)]


class ContractModel(BaseModel):
    """Strict immutable base for every public contract."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
        allow_inf_nan=False,
    )

    supported_major: ClassVar[int] = 1

    contract_name: NonEmptyString
    contract_version: SemanticVersion
    producer: NonEmptyString
    created_at: datetime
    correlation_id: CorrelationId

    @field_validator("created_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        """Reject timestamps whose instant cannot be reconstructed."""
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("created_at must include a UTC offset")
        return value

    @field_validator("contract_version")
    @classmethod
    def reject_unknown_major(cls, value: str) -> str:
        """Reject incompatible major contract versions at the boundary."""
        match = re.match(SEMVER_PATTERN, value)
        if match is None or int(match.group(1)) != cls.supported_major:
            raise ValueError(f"unsupported contract major version: {value}")
        return value


class DatasetBoundContract(ContractModel):
    """Base for contracts tied to one immutable dataset version."""

    dataset_id: UUID
    dataset_version_id: UUID


class RunBoundContract(DatasetBoundContract):
    """Base for contracts tied to one reproducible run."""

    run_id: UUID
    method_version: SemanticVersion
