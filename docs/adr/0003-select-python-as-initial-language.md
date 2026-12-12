# 0003 — Select Python as the initial language

## Status

Accepted

## Context

The bootstrap needs a portable CLI and maintainable tooling. Future evidence collectors or
consumers may be implemented in several languages.

## Decision

Use CPython 3.11–3.14 for the initial package, with 3.11 as the syntax and typing baseline.
Use the standard library for the CLI and declare further versions after verification.

## Alternatives considered

An initial Go or Rust executable offers an independent binary and introduces a different
toolchain. Python 3.12 or newer as a minimum offers newer language features and reduces
compatibility with existing Python environments.

## Consequences

Python packaging and CI define the first public entry points. Future interoperability can be
addressed through explicit contracts when concrete integrations appear. Collector technology,
snapshot format, and process boundaries are open architecture decisions.

## References

- [Package manifest](../../pyproject.toml)
- [Architecture overview](../architecture/README.md)
