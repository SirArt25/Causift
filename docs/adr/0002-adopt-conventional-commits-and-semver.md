# 0002 — Adopt Conventional Commits and SemVer

## Status

Accepted

## Context

Squash commits should capture a clear reason for each change. Contributors and users need a
predictable way to identify release impact and compatibility changes.

## Decision

Use Conventional Commits 1.0.0 for local subjects and PR titles. Use the validated PR title for
the squash subject. Use SemVer 2.0.0 for releases, `v`-prefixed tags, and a curated
Keep a Changelog document.

## Alternatives considered

Free-form subjects offer flexibility at the cost of consistent categorization. Fully automatic
release calculation and changelog generation reduce manual work and require commit metadata to
capture all compatibility and user-facing impact accurately.

## Consequences

A shared validator checks subjects at the hook and PR boundary. Maintainers review actual user
impact and prepare release notes and version changes explicitly. Stable interface guarantees begin
with the documented stable contract.

## References

- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
- [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
- [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
- [Release process](../development/releases.md)
