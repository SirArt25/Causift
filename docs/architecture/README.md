# Architecture overview

Causift aims to make execution differences observable, understandable, and actionable. An
investigation may draw on configuration, dependencies, runtime behavior, performance, side
effects, and artifacts. Reports should make the provenance of relevant observations clear
and indicate uncertainty when evaluating plausible explanations.

The current package contains the CLI entry points. The console script and `python -m causift`
delegate to `causift.cli.main`. The package reads its version from installed metadata.
Development and release verification tooling lives outside the package.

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

- Which pair of executions should the first workflow support, and which evidence can it safely
  collect?
- How should the project represent identity, ordering, provenance, and uncertainty across runs?
- What redaction, retention, and validation guarantees must the first snapshot format provide?
- How should comparisons handle nondeterminism, missing evidence, and platform differences?

Use [ADRs](../adr/README.md) when these choices are ready to be made.
