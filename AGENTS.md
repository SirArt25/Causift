# Causift contributor instructions

Causift is an Apache 2.0 Execution Difference Debugger. Its purpose is to help engineers
understand why executions differ using verifiable evidence. The CLI records and compares
[local Python execution evidence](docs/adr/0006-first-execution-evidence.md) and optional
[script fingerprints](docs/adr/0007-script-content-fingerprints.md). Implement product
capabilities only when the task calls for them.

## Repository map

- `src/causift/` contains the typed Python package and CLI entry points.
- `tests/unit/`, `tests/integration/`, and `tests/e2e/` organize tests by scope.
- `scripts/` contains development and release verification tools.
- `.github/` contains automation and contribution templates.
- `docs/` contains architecture, ADRs, governance, and development guides.
- `pyproject.toml` is the source of package metadata, version, and tooling configuration.
  `uv.lock` records the resolved dependencies.

## Engineering principles

1. Put correctness before optimization.
2. Use evidence before assumptions.
3. Prefer simplicity before abstraction.
4. Prefer composition over unnecessary inheritance.
5. Use explicit contracts and clear responsibilities.
6. Make behavior deterministic where appropriate.
7. Design for privacy first.
8. Preserve backward compatibility for stable public interfaces.
9. Add tests for behavioral changes.
10. Avoid speculative architectural complexity.
11. Avoid unnecessary dependencies.
12. Report only test results you observed.
13. Surface errors explicitly.
14. Keep unrelated files and user changes untouched.
15. Claim causal proof only when the evidence supports it.

## Local checks

Use CPython 3.11–3.14 and uv 0.13.13 or newer. Use Ruff's 100-character line length and
strict mypy for production code. Add explicit argument and return types to public functions.

```sh
uv sync --locked
uv lock --check
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
uv run pytest --cov=causift --cov-report=term-missing
uv run pre-commit run --all-files
uv build --no-sources
uv run --locked python scripts/smoke_dist.py
```

Use pytest markers `unit`, `integration`, and `e2e` to run subsets, for example
`uv run pytest -m integration`. Keep tests deterministic and use `tmp_path` for temporary files.
Install the Git hooks using the commands in [CONTRIBUTING.md](CONTRIBUTING.md).

## Changes and security

Use a short-lived branch off `main` and Conventional Commits for commits and PR titles.
Squash PRs into `main`. Keep changes focused and document user-facing behavior, compatibility
effects, and lasting decisions. Use the [ADR template](docs/adr/TEMPLATE.md) and keep
changelog entries under `Unreleased` until a release.

Manage Python dependencies with uv. Update both the manifest and lockfile for dependency
changes and verify with `uv lock --check` and `uv sync --locked`. Pin external GitHub Actions to
verified commit SHAs. Keep default CI permissions read-only or narrower.

Use synthetic examples and sanitized diagnostics. Keep credentials, private keys, snapshots,
and real execution evidence out of commits, test fixtures, logs, and public issue reports.
Collection and sharing must follow [SECURITY.md](SECURITY.md), including local storage,
redaction before persistence, and explicit consent for telemetry.

A change is done after running the relevant checks, reviewing the diff for unrelated files
and secrets, and updating tests and documentation where needed. Report failed, blocked, or
unrun checks and distinguish local results from hosted CI results.
