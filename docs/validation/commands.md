---
title: Core Validation Commands
status: active
owner: Core maintainers
version: 1.0.0
last_reviewed: 2026-07-18
release: all
requirements:
  - DOC-reproducible-builds
tests:
  - local-core-quality-suite
components:
  - pyproject.toml
  - uv.lock
---

# Core Validation Commands

Run with uv 0.11.29 and CPython 3.12.13:

```bash
uv sync --frozen --all-groups
uv run ruff format --check .
uv run ruff check .
uv run mypy
uv run pytest --cov --cov-report=term-missing
uv run python scripts/export_schemas.py
uv build
uv run bandit -c pyproject.toml -r src
uv run pip-audit
```

Generated schemas and `uv.lock` are committed and must not be hand-edited.
