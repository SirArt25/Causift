# 0004 — Adopt the src package layout

## Status

Accepted

## Context

Tests and CLI examples should exercise the installed package. The repository also contains
test fixtures, development scripts, and governance files.

## Decision

Put the Python package under `src/causift`, use editable installs during development, and test
built distributions in separate temporary environments. Define the CLI entry point in package
metadata and use installed metadata for the version. Ship `py.typed` with the package.

## Alternatives considered

A flat package layout permits importing directly from a checkout and can hide packaging errors.
A generated version module introduces synchronization or build-time code for a value already
available from distribution metadata.

## Consequences

Contributors install the project before running its CLI or tests. Release verification exercises
both distributions and the console and module entry points.

## References

- [Python Packaging User Guide on src and flat layouts](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Development guide](../development/README.md)
