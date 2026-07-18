---
title: Setnostic Core Dependency Policy
status: active
owner: Core maintainers
version: 1.0.0
last_reviewed: 2026-07-18
release: all
requirements:
  - SEC-dependency-governance
  - SCI-reproducibility
---

# Setnostic Core Dependency Policy

Setnostic Core keeps runtime dependencies especially small because it is public, embedded by the private platform, used in scientific validation, and expected to produce reproducible artefacts.

## Approved foundation

H-02A was approved by the founder on 2026-07-18. The Phase 0 runtime contains only Pydantic for typed contracts and JSON Schema for independent schema validation. Ruff, mypy, pytest, pytest-cov, Hypothesis, pip-audit, Bandit, uv, and Hatchling are development/build tools rather than core scientific runtime behavior.

Polars, DuckDB, Arrow, NumPy, SciPy, statistical packages, scikit-learn, model families, Optuna, explainability packages, and serialization runtimes require later milestone-specific approval and benchmark evidence.

## Admission requirements

A runtime dependency must:

1. satisfy a current approved requirement that cannot reasonably use the standard library or an existing dependency;
2. have a compatible licence, active maintenance, security policy, and predictable release history;
3. support the approved Python/platform matrix with wheels or a reviewed source-build path;
4. expose deterministic configuration where scientific results depend on it;
5. document version-sensitive numerical behavior, randomness, threading, and hardware effects;
6. have reference, property, compatibility, and reproducibility tests where relevant;
7. remain behind a Setnostic contract when replacement is plausible;
8. include a removal/migration plan.

## Reproducibility

Public requirement ranges define compatibility; committed locks define development and validation environments. Release evidence records Python, platform, direct/transitive versions, native libraries, seeds, configuration, and artefact hashes. A dependency upgrade that changes scientific output requires method-version and benchmark review, not only a package-version change.

## Licence and security

MIT, Apache-2.0, BSD, ISC, PSF, and similarly permissive dependencies use the normal review path. Copyleft, source-available, custom, non-commercial, field-of-use, or ambiguous licences require explicit founder/legal review. Known malicious, yanked, unmaintained, archived, or unresolved critical/high-risk dependencies are not admitted.

Development-only MPL-2.0 tools may be used unmodified when they are not shipped as runtime. Notices and attribution are preserved.
