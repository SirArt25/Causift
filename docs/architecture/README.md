# Architecture overview

Causift aims to make execution differences observable, understandable, and actionable. An
investigation may draw on configuration, dependencies, runtime behavior, performance, side
effects, and artifacts. Reports should make the provenance of relevant observations clear
and indicate uncertainty when evaluating plausible explanations.

The console script and `python -m causift` delegate to `causift.cli.main`. The package reads
its version from installed metadata. Development and release verification tooling lives
outside the package.

## First investigation

`causift.record` runs a trusted script under the current Python interpreter. A normal exit
produces one local [v1 JSON file](../adr/0006-first-execution-evidence.md). The
`causift.evidence` module validates two files and compares their recorded fields independently
of the runner. The [example](../../examples/README.md#first-investigation) exercises both
commands and shows how to check one possible explanation with a controlled rerun.

## Script provenance

The recording coordinator optionally brackets the unchanged Python invocation with
two SHA-256 reads. It stages v2 only when the observations agree. The reader validates
the version-specific fields and normalizes both formats into one evidence object with
an optional digest. Comparison reports availability or changed content after the flags
without reopening a script. See [ADR-0007](../adr/0007-script-content-fingerprints.md).

## Design constraints

- Start with concrete use cases and small typed interfaces. Introduce boundaries when the
  implementation has a specific reason to change independently.
- Favor deterministic output and separate observations from interpretations. Support claims of
  cause with appropriate evidence.
- Apply [security requirements](../../SECURITY.md) before introducing collection, persistence,
  import, or sharing.
- Prefer explicit, versioned interchange contracts when a format is needed. Keep integration
  with future languages possible without defining an interface in advance.

## Open questions

- How should the project represent identity, ordering, provenance, and uncertainty across runs?
- [ADR-0007](../adr/0007-script-content-fingerprints.md) proposes opt-in entry script
  fingerprints. How should future formats identify other inputs while keeping paths private?
- How should comparisons handle nondeterminism, missing evidence, and platform differences?

Use [ADRs](../adr/README.md) when these choices are ready to be made.
