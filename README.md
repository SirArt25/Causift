# Causift

**Execution Difference Debugger**

**Find what changed. Understand why.**

Causift's mission is to make software execution differences observable, understandable, and
actionable. When one run succeeds and another fails, the relevant change might be in the inputs,
configuration, dependencies, environment, or runtime behavior. That evidence is often scattered
across logs, machines, and artifacts. Causift aims to bring it together for investigation.

## Development status

The project is in early development. The current package provides a CLI with help and version
output. The first tagged release has yet to be prepared.

Planned capabilities include:

- Recording and inspecting executions.
- Comparing environments, dependencies, and configuration provenance.
- Detecting runtime divergence, performance regressions, and changes to side effects or artifacts.
- Investigating plausible causes with supporting evidence and human-readable or machine-readable
  reports.

Python is the initial implementation language. The project follows an open-core model with an
Apache 2.0 community edition. Any future commercial enterprise capabilities would be maintained
separately.

## Local setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.10.12 or newer and use
CPython 3.11 through 3.14. From the repository root:

```sh
uv sync --locked
uv run causift --help
uv run causift --version
uv run python -m causift --help
```

The version command prints `causift 0.1.0`.

## Contributing

Read [the contribution guide](CONTRIBUTING.md), [architecture notes](docs/architecture/README.md),
and [code of conduct](CODE_OF_CONDUCT.md). Use GitHub issues for bugs and proposals. Report
vulnerabilities through the private channel in [SECURITY.md](SECURITY.md).

## License

The community edition is licensed under the [Apache License 2.0](LICENSE).
