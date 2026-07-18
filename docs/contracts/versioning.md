---
title: Public Contract Versioning
status: active
owner: Core maintainers
version: 1.0.0
last_reviewed: 2026-07-18
release: private-alpha-foundation
requirements:
  - DOC-versioned-contracts
  - REL-contract-compatibility
tests:
  - tests/contracts/test_contracts.py
components:
  - src/setnostic_core/contracts
---

# Public Contract Versioning

Every serialized Setnostic Core contract declares its name, semantic version, producer,
timezone-aware creation instant, and correlation identifier. Dataset- and run-bound contracts
add immutable dataset/run identifiers and the method version that produced the result.

Readers reject unknown major versions. A minor release may add optional fields or enum values only
when older readers remain safe; changing meaning, units, required fields, or numerical semantics is
a major change. Patch releases may clarify metadata without changing accepted or emitted data.

Contracts forbid unknown fields at validation boundaries so accidental platform, tenant, HTTP, or
provider data cannot silently enter the scientific model. Compatibility transformations must be
explicit, versioned, tested, and loss-aware.
