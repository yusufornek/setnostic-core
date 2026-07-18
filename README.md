# Setnostic Core

Setnostic Core is the planned Apache-2.0 scientific and machine-learning engine for Setnostic. It will provide deterministic, versioned contracts and methods for tabular-data ingestion, profiling, quality analysis, evidence, ML readiness, leakage-safe training, evaluation, explainability, and artefact creation.

## Current status

Foundation implementation. Versioned Phase 0 contracts, JSON Schema export, and validation tests
exist; no ingestion, profiling, training, or production-ready scientific method exists yet.

The first implementation milestone is limited to contracts, method governance, test infrastructure,
and a traced local boundary proof. Foundation dependencies were approved under H-02A on
2026-07-18; later scientific, ML, AI, auth, and reporting dependencies remain gated.

## Local validation

Use uv 0.11.29 and CPython 3.12.13. The authoritative command list and security checks are in
[Core validation commands](docs/validation/commands.md).

## Boundary

Core must not depend on tenancy, authentication, billing, HTTP, UI, cloud providers, or the private Setnostic platform. Platform/core communication uses versioned, serializable contracts.

## Authoritative planning sources

Until the approved documents are copied into their permanent repository locations, the local planning workspace contains:

- [Product and system design](../docs/superpowers/specs/2026-07-18-setnostic-product-and-system-design.md)
- [Private Alpha implementation plan](../docs/superpowers/plans/2026-07-18-setnostic-private-alpha-implementation-plan.md)
- [Decision register](../docs/discovery/2026-07-18-setnostic-decision-register.md)

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
