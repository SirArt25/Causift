# Architecture overview

Causift aims to make execution differences observable, understandable, and actionable. An
investigation may draw on configuration, dependencies, runtime behavior, performance, side
effects, and artifacts. Reports should make the provenance of relevant observations clear
and indicate uncertainty when evaluating plausible explanations.

The console script and `python -m causift` delegate to `causift.cli.main`. The package reads
its version from installed metadata. Development and release verification tooling lives
outside the package.

## Implementation map

The package has no runtime dependencies. Its current boundaries are:

| Module | Responsibility |
| --- | --- |
| [`cli.py`](../../src/causift/cli.py) | Parse arguments, dispatch commands, print sanitized diagnostics and comparison results. |
| [`record.py`](../../src/causift/record.py) | Validate the destination, run the child, observe fingerprints, and publish complete evidence without overwriting. |
| [`evidence.py`](../../src/causift/evidence.py) | Model observations, serialize and validate versioned JSON, and compare fields deterministically. |
| [`__init__.py`](../../src/causift/__init__.py) | Read the version from installed package metadata. |
| [`__main__.py`](../../src/causift/__main__.py) | Route `python -m causift` through the same CLI as the console script. |

`record` passes a validated request to the runner and serializes the resulting `Evidence`.
`diff` loads and validates each file, then compares the normalized observations without
running a child or opening the original script. Neither command performs causal diagnosis.

## First investigation

`causift.record` runs a trusted script under the current Python interpreter. A normal exit
produces one local [v1 JSON file](../adr/0006-first-execution-evidence.md). The
`causift.evidence` module validates two files and compares their recorded fields independently
of the runner. The [example](../../examples/README.md#first-investigation) exercises both
commands and shows how to check one possible explanation with a controlled rerun.

The child inherits the working directory and environment, with an optional flag override.
Its standard streams use the null device. The timeout applies to the direct child process.
After a supported exit, the recorder stages JSON in the destination directory and hard-links
the completed file to a new destination. A successful recording returns 0 independently of
the child's recorded exit code. See [recording constraints](../../SECURITY.md#local-recordings).

## Script provenance

The recording coordinator optionally brackets the unchanged Python invocation with
two SHA-256 reads. It stages v2 only when the observations agree. The reader validates
the version-specific fields and normalizes both formats into one evidence object with
an optional digest. Comparison reports availability or changed content after the flags
without reopening a script. See [ADR-0007](../adr/0007-script-content-fingerprints.md).

This feature is implemented in the checkout and remains unreleased. Default recordings
remain v1, and the released 0.1.0 reader rejects v2. The reader caps either format at
4096 bytes and rejects duplicate keys, extra fields, unsupported versions, and invalid types.
Comparison order is exit code, Python version, sorted flag names, then fingerprint.
Missing observations are reported as unrecorded rather than inferred values.

The [guided investigations](../../examples/README.md#deep-investigations) demonstrate why
matching observations can hide different outcomes. Their input tables, reports, and totals
are checked by the demo itself; Causift does not collect them.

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
- Beyond the entry-script fingerprints in [ADR-0007](../adr/0007-script-content-fingerprints.md),
  how should future formats identify other inputs while keeping paths private?
- How should comparisons handle nondeterminism, missing evidence, and platform differences?

Use [ADRs](../adr/README.md) when these choices are ready to be made.
