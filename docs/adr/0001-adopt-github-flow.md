# 0001 — Adopt GitHub Flow

## Status

Accepted

## Context

Causift starts with one maintainer and expects contributions from forks. The project needs a
releasable integration branch and a review process that can grow with the community.

## Decision

Use `main` as the permanent integration branch. Make changes in short-lived branches, review
through pull requests, squash-merge, and delete branches after merge. Tag releases on tested
commits from `main`.

## Alternatives considered

Git Flow offers dedicated integration and release branches with more synchronization work.
Direct commits offer fewer steps and omit the shared PR review and check history.

## Consequences

One branch defines the integrated state. Contributors synchronize with it frequently. The
repository maintainer configures GitHub branch protections after checks have run successfully.

## References

- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
- [Contribution workflow](../../CONTRIBUTING.md)
- [GitHub settings](../governance/github-settings.md)
