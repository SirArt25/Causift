# Contributing to Causift

Use a GitHub issue for bugs or proposals. Include the version, a minimal reproduction, and
sanitized logs for bugs. For feature proposals, describe the workflow and the outcome you need.
Use [private vulnerability reporting](SECURITY.md) for security issues. Follow the
[code of conduct](CODE_OF_CONDUCT.md) in project spaces.

## Set up the project

Install Git, [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.13.13 or newer, and
use CPython 3.11 through 3.14. Fork the repository if you lack write access, then clone your
fork and add the project as `upstream`. In a maintainer clone, use `origin` for the project remote.

```sh
git remote add upstream https://github.com/SirArt25/Causift.git  # fork clones only
uv sync --locked
uv run pre-commit install
uv run pre-commit install --hook-type commit-msg
uv run pre-commit run --all-files
```

## Work on a short-lived branch

Start from the current upstream `main`. Substitute `origin` for `upstream` in a maintainer clone.

```sh
git fetch upstream
git switch -c feat/12-environment-collector upstream/main
```

Use a lowercase, hyphenated description and optionally include the issue number. The supported
prefixes are `feat/`, `fix/`, `refactor/`, `perf/`, `docs/`, `test/`, `build/`, `ci/`,
`chore/`, `style/`, and `revert/`. For example, `fix/24-invalid-snapshot` and
`chore/repository-bootstrap` identify the purpose of each branch.

Before publishing a branch, use `git fetch upstream` and `git rebase upstream/main` as needed.
Read both sides of each conflict, resolve by intent, and rerun the affected checks. Use
`git rebase --abort` to return to the pre-rebase state if needed. For a published branch, use
GitHub's **Update branch** if offered, or coordinate first and update a replacement branch if
avoiding a history rewrite. Keep `main` releasable and delete short-lived branches after merge.
After confirming that your work is incorporated, delete your local branch. Git's `git branch -d`
may refuse a squash-merged branch because the original commits are absent from `main`.

## Local assistant files

[AGENTS.md](AGENTS.md) is the shared contributor guide for this repository. Read it when
working with Codex, Claude, or another coding assistant, and keep project-wide guidance there.

Git ignores `.claude/`, `.codex/`, `CLAUDE.local.md`, and `AGENTS.override.md` at any depth
for local settings, working state, and personal instructions. Shared `AGENTS.md` and
`CLAUDE.md` files are not ignored. Keep secrets and real execution evidence out of assistant
prompts and committed documentation; see [SECURITY.md](SECURITY.md).

These are Git exclusions, not assistant access controls. They do not stop a tool from
reading files or sending data externally, and they do not untrack files already committed.
Use `git check-ignore -v PATH` to inspect a local file's matching rule.

## Write Conventional Commits

Use `<type>[optional scope]: <description>` for commit subjects and pull request titles.
Choose a lowercase type from `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`,
`build`, `ci`, `chore`, or `revert`. Use an imperative, concise subject that says what
changes. Prefer focused commits. Use a body to explain complex changes and a footer such as
`Refs: #24` to link relevant issues. Separate the subject, body, and footers with blank lines
where applicable.

Scopes are optional and extensible. Common scopes include `cli`, `capture`, `storage`, `diff`,
`analysis`, `report`, `config`, `security`, `deps`, and `release`. Dependabot uses the same
format, with subjects such as `build(deps-dev): bump pytest from 9.0.1 to 9.0.2`.

```text
feat(cli)!: redesign command interface

BREAKING CHANGE: The execution name is now mandatory.
```

Use `!` before the colon to flag a breaking change in the subject. Explain the break and
migration path in a `BREAKING CHANGE:` footer. The local commit hook and PR title check both
validate subject syntax. Reviewers check clarity, imperative wording, and release impact.
See [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/).

## Develop and verify

Use Ruff formatting and linting, explicit types for public functions, and strict mypy for the
production package. Add behavior-focused tests for changes and use synthetic fixtures for
execution-related data. See the [development guide](docs/development/README.md) for the full
check suite, test categories, and dependency updates.

Open a PR against `main`. Describe the motivation, implementation, tests, documentation, and
any compatibility or security effects. Link the relevant issues and keep the change scoped.
Reviewers should check correctness, failure cases, privacy, public interfaces, and whether the
tests exercise the behavior. Resolve review conversations and wait for CI. Squash-merge using the
validated PR title and its description, carrying over any breaking-change footer.

A change is done when all affected checks pass, behavior tests and documentation reflect the
change, security implications are addressed, and verification gaps are recorded in the PR. Add
an `Unreleased` changelog entry when the change affects users. Use an [ADR](docs/adr/README.md)
for decisions with lasting architectural or engineering consequences. See the
[release process](docs/development/releases.md) for version updates and tags.
