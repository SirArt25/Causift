# Development

Install the locked environment and run checks from the repository root.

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

Run `uv run ruff format .` to format your changes. Ruff checks import ordering, unused
imports and variables, basic errors, modernization, bug-prone patterns, and common
simplifications. Mypy applies strict mode to the production package from the Python 3.11
baseline. If a future third-party type boundary needs an exception, keep it narrowly scoped
and document the reason next to it.

## Test categories

Name test modules `test_*.py` and cases `test_*`, and mark tests by purpose.

| Category | Scope | Command |
| --- | --- | --- |
| Unit | Focused behavior in one process | `uv run pytest -m unit` |
| Integration | Collaboration with a tool or subprocess | `uv run pytest -m integration` |
| End-to-end | User-facing entry points | `uv run pytest -m e2e` |

Use fixtures to share setup, parametrization for related cases, and `tmp_path` for files. Prefer
deterministic synthetic inputs. The coverage run traces subprocesses exercised by CLI tests,
reports statements and branches, and enforces an 80% threshold for `causift`.

GitHub Actions runs the test matrix on Linux for all declared Python versions. macOS and Windows
jobs exercise the latest declared Python version. The packaging job installs the built wheel and
source archive in clean environments outside the checkout. It checks both CLI entry points
and compares recordings of a synthetic script from each installed distribution.

## Choose checks for a change

Use the full suite above for changes spanning the package or release tooling. During
development, start with the checks closest to the affected behavior:

| Change | Focused verification |
| --- | --- |
| Evidence validation or comparison | `uv run pytest tests/unit/test_evidence.py tests/unit/test_fingerprint.py` |
| Script execution or publication | `uv run pytest tests/integration/test_record.py tests/unit/test_fingerprint.py` |
| CLI arguments, output, or statuses | `uv run pytest tests/unit/test_cli.py tests/e2e/test_cli.py` |
| Guided investigations | `uv run pytest tests/e2e/test_deep_investigations.py` |
| Packaging or entry points | Build and run `scripts/smoke_dist.py` using the commands above. |
| Documentation or ignore rules | Check local links and documented behavior, run repository hygiene hooks, and verify exclusions with `git check-ignore`. |

Changes to runtime behavior also need Ruff, strict mypy, and the broader test suite before
completion. For documentation-only changes, runtime tests and distribution builds are
usually unnecessary. Report exactly which checks ran and any failures or gaps.

Keep [README.md](../../README.md), [AGENTS.md](../../AGENTS.md), examples, and relevant
ADRs consistent when a contract changes. Distinguish released behavior from the checkout:
the current package version remains 0.1.0 even though unreleased v2 support is implemented.

## Dependency changes

Use `uv add --dev PACKAGE` for a justified development dependency or
`uv lock --upgrade-package PACKAGE` to refresh a locked version. Keep runtime dependencies minimal.
Review changes to both `pyproject.toml` and `uv.lock` when relevant and verify using
`uv lock --check` and `uv sync --locked`. When changing CPython support, update package metadata,
Ruff and mypy baselines as needed, the CI matrix, and documentation together.

## Dependency audit

Run these steps against public vulnerability data, using Python 3.11 to match the audit job.
The export includes all dependency groups and wheel hashes. pip-audit evaluates environment
markers for the Python version and platform it runs on. Dependabot complements this check with
repository dependency monitoring once enabled. The build backend is included in the security
group so its pinned release is audited too.

```sh
uv export --locked --all-groups --no-emit-project --output-file /tmp/causift-requirements.txt
uv run --locked --group security --python 3.11 pip-audit \
  --disable-pip --require-hashes --requirement /tmp/causift-requirements.txt
```

Use a writable temporary path on Windows. Triage audit failures by confirming the advisory and
updating affected dependencies. Record the decision and scope if a temporary exception is
needed. The all-files pre-commit check looks for private-key markers. GitHub secret scanning and
push protection complement it with provider-aware patterns.

## Workflow changes

Run [actionlint](https://github.com/rhysd/actionlint) from the repository root after updating
workflows. Verify external action pins against their upstream release tags and annotate them
with the release version. Keep pull request workflows secret-free and use the read-only
`pull_request` trigger for checks that execute contribution code.

Causift uses the SHA-256 Git object format. When changing the checkout action, verify that it
supports this format and can fetch the synthetic merge commit for a pull request.

## Provenance verification

Run `uv run pytest tests/unit/test_fingerprint.py` for exact-byte and filesystem cases.
Use synthetic scripts and inject read failures instead of relying on account permissions.
The distribution smoke check runs default, opt-in, mixed and control comparisons outside
the checkout for each installed archive.

For the 0.2.0 release, also run the
[cross-version recording checks](plans/342345500-recording-compatibility.md)
against the published 0.1.0 wheel.
