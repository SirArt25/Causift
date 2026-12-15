# Causift contributor instructions

Causift is an Apache 2.0 Execution Difference Debugger. Its purpose is to help engineers
understand why executions differ using verifiable evidence. The CLI records and compares
[local Python execution evidence](docs/adr/0006-first-execution-evidence.md) and optional
[script fingerprints](docs/adr/0007-script-content-fingerprints.md). Implement product
capabilities only when the task calls for them.

## Current scope and contracts

- The released 0.1.0 CLI records v1 evidence. This checkout also implements opt-in v2
  fingerprints; these are still under `Unreleased` in [CHANGELOG.md](CHANGELOG.md).
  Package metadata remains 0.1.0 until the next release, so version output alone does not
  distinguish the checkout from the release.
- `record` runs a trusted Python script with the current interpreter and saves its exit
  code, Python version, and at most one explicitly selected boolean environment flag.
  `--fingerprint-script` adds one digest after matching SHA-256 reads of the entry file
  before and after execution.
- Successful recording returns 0 even when the child exits nonzero. `diff` returns 0 for
  equal observations, 1 for differences (including missing observations), and 2 on error.
  Put recorder options before the script; remaining arguments belong to the script.
- Default output stays v1. Readers accept v1 and v2; the released 0.1.0 reader rejects v2.
  Preserve strict validation, the 4096-byte input limit, deterministic comparison order,
  sanitized errors, and publication without replacing an existing destination.
- Evidence excludes script paths, arguments, source, standard streams, imports, input data,
  and unrelated environment values. A fingerprint is sensitive derived data, not proof
  of what Python executed. Equal evidence does not imply equal behavior or correct results.
- Runtime tracing, dependency inventories, performance analysis, and automatic causal
  diagnosis are future goals. Do not describe them as available capabilities.

## Repository map

- `src/causift/cli.py` owns argument parsing, command dispatch, diagnostics, and exit statuses.
- `src/causift/record.py` runs scripts, observes optional fingerprints, and publishes evidence.
- `src/causift/evidence.py` owns the evidence model, versioned JSON, validation, and comparison.
- `src/causift/__init__.py` reads installed package metadata; `__main__.py` delegates to the CLI.
- `tests/unit/`, `tests/integration/`, and `tests/e2e/` organize tests by scope.
- `examples/` contains synthetic investigations and their walkthroughs. Demo reports and
  calculated totals are separate from the evidence collected by Causift.
- `scripts/` contains development and release verification tools.
- `.github/` contains automation and contribution templates.
- `docs/` contains architecture, ADRs, governance, and development guides.
- `pyproject.toml` is the source of package metadata, version, and tooling configuration.
  `uv.lock` records the resolved dependencies.

Start with [README.md](README.md) for usage, [architecture](docs/architecture/README.md)
for module responsibilities, and [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution
workflow. Consult [ADR-0006](docs/adr/0006-first-execution-evidence.md) and
[ADR-0007](docs/adr/0007-script-content-fingerprints.md) before changing evidence contracts.
The [development guide](docs/development/README.md) maps changes to checks.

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

For documentation-only changes, check local links, examples against the implementation,
and repository hygiene. For ignore-rule changes, use `git check-ignore` to verify both
ignored local files and retained shared files. Do not claim the runtime suite was run
when only documentation checks were needed.

## Changes and security

For each ticket, create a new short-lived branch from the latest upstream `main` using
`<type>/<ticket-id>-<short-description>`. Save the plan in
`docs/development/plans/<ticket-id>-<short-description>.md`. Commit and push the plan
to the ticket branch and verify the remote commit before implementation. Keep the ticket's
code, tests, documentation, and verification results on that branch. Start a fresh branch
for the next ticket.

Use Conventional Commits for commits and PR titles.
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

Keep shared contributor guidance in this tracked `AGENTS.md`. Local Claude and Codex
configuration and personal instruction overrides are ignored as documented in
[CONTRIBUTING.md](CONTRIBUTING.md#local-assistant-files). Git ignore rules prevent accidental
tracking; they do not restrict an assistant's file access or external data transfer.

A change is done after running the relevant checks, reviewing the diff for unrelated files
and secrets, and updating tests and documentation where needed. Report failed, blocked, or
unrun checks and distinguish local results from hosted CI results.
