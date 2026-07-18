# Setnostic Core

Setnostic Core is the planned Apache-2.0 scientific and machine-learning engine for Setnostic. It will provide deterministic, versioned contracts and methods for tabular-data ingestion, profiling, quality analysis, evidence, ML readiness, leakage-safe training, evaluation, explainability, and artefact creation.

## Current status

Repository bootstrap only. No runtime package or public API exists yet, and nothing in this repository should be treated as production-ready scientific software.

The first implementation milestone is limited to contracts, method governance, test infrastructure, and a traced local boundary proof. Runtime dependencies require the approved dependency gate before they are added.

## Boundary

Core must not depend on tenancy, authentication, billing, HTTP, UI, cloud providers, or the private Setnostic platform. Platform/core communication uses versioned, serializable contracts.

## Authoritative planning sources

Until the approved documents are copied into their permanent repository locations, the local planning workspace contains:

- [Product and system design](../docs/superpowers/specs/2026-07-18-setnostic-product-and-system-design.md)
- [Private Alpha implementation plan](../docs/superpowers/plans/2026-07-18-setnostic-private-alpha-implementation-plan.md)
- [Decision register](../docs/discovery/2026-07-18-setnostic-decision-register.md)

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
