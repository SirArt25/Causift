# 0005 — Select the development toolchain

## Status

Accepted

## Context

Local contributors and hosted CI need consistent tools and dependency versions. The first
distribution is pure Python with no runtime dependencies.

## Decision

Use uv, the uv build backend, PEP 735 dependency groups, and a universal lockfile. Use Ruff
for linting and formatting, strict mypy for source typing, pytest and pytest-cov for tests, and
pre-commit for local checks and the commit-message hook. Use GitHub Actions for hosted
verification, Dependabot for update monitoring, and pip-audit for known dependencies with
published vulnerabilities. Reuse the locked Ruff and Conventional Commit validator in local
hooks and CI.

## Alternatives considered

Several standalone tools could manage environments, formatting, import ordering, and package
builds independently. A dedicated validator for PR titles could reduce per-run setup and
introduce a second rule set to keep aligned with local policy. Hatchling is another maintained
build backend with flexibility beyond the needs of the current package.

## Consequences

Tool configuration lives in the project manifest. Quality checks use the committed lockfile,
which carries resolved dependency versions and hashes across supported platforms. The build
backend is pinned and included in the audit group. GitHub settings and hosted workflow runs
remain maintainer-controlled.

## References

- [uv build backend](https://docs.astral.sh/uv/concepts/build-backend/)
- [Dependency groups specification](https://packaging.python.org/en/latest/specifications/dependency-groups/)
- [Development checks](../development/README.md)
