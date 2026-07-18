# Setnostic Core Agent Instructions

## Scope

This repository owns deterministic scientific and ML computation, versioned public contracts, validation evidence, benchmarks, artefact formats, and scientific documentation.

It does not own SaaS tenancy, identity, authorization, billing, HTTP endpoints, provider credentials, UI, hosted operations, or commercial policy.

## Required reading

Before changing behavior, read:

1. the approved product/system design;
2. the Private Alpha implementation plan and current milestone;
3. the linked requirement and method specification;
4. the closest nested `AGENTS.md`, when one exists;
5. existing contracts and tests for the affected module.

During local bootstrap, the approved planning documents are one directory above this repository under `../docs/`.

## Scientific rules

- Dataset-specific values must come from deterministic code, never an LLM.
- Every public method requires a versioned specification, formula, assumptions, applicability, limitations, references, numerical tolerance, fixtures, and validation evidence.
- Exact, sampled, and approximate results must be distinguishable in contracts and output.
- Time, randomness, filesystem access, and external execution must enter through testable interfaces.
- Preserve seeds, versions, configuration, fold results, environment identity, and artefact hashes for reproducibility.
- Fit preprocessing only within training folds; keep the final test set isolated from selection and optimization.
- Reject unsupported or scientifically invalid operations with stable typed errors.

## Architecture rules

- Modules communicate through their public contracts and do not import another module's internals.
- Core packages must not import platform, web, authentication, billing, tenant, or cloud-provider code.
- Avoid global mutable state and hidden I/O.
- Prefer small focused files and explicit capability interfaces.
- Contract-breaking changes require a versioned migration/compatibility decision.

## Testing rules

Behavior changes require the smallest relevant combination of:

- unit and contract tests;
- analytically known-answer fixtures;
- reference comparisons;
- property-based and metamorphic tests;
- numerical-tolerance tests;
- leakage and reproducibility tests;
- compatibility and benchmark checks.

Never weaken a scientific assertion merely to make a test pass. Document and justify any tolerance change.

## Human gates

Stop for founder approval before adding or materially upgrading runtime dependencies, changing public contracts incompatibly, publishing the repository, accepting critical/high security risk, or representing a method as independently reviewed or production-ready.

## Commands

No toolchain commands are authoritative during repository bootstrap. The first toolchain change must document and add reproducible lint, type, test, build, and documentation commands before feature code is accepted.

## Completion report

Report changed files, commands and results, scientific/security implications, residual risks, skipped checks, and traceability updates. Never claim a test, benchmark, review, or reference was completed when it was not.
