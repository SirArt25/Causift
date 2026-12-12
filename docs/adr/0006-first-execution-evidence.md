# 0006 — Record and compare the first Python execution evidence

## Status

Proposed for review with the first working milestone

## Context

A developer runs the same Python command twice. One run succeeds and the other fails.
The [first investigation example](../../examples/README.md#first-investigation) reproduces that
case with a fixed sample record and one boolean configuration setting. In the example code,
requiring a label causes the record to fail validation because it has no label. The example
uses synthetic data and runs independently of Causift.

## Decision

Use `causift record` to run a trusted Python script with the current interpreter. Pass an
argument list directly to Python. Keep standard streams out of the recording. Permit one
explicit boolean environment override so the example and other scripts share the same CLI.
This generalizes the original proposal's example-specific `require_label` field.

Store one UTF-8 JSON object per file. The v1 contract requires exactly these fields.

| Field | Accepted value and source |
| --- | --- |
| `schema_version` | Integer `1`, written by the recorder. |
| `exit_code` | Integer from a normal process exit in the portable range 0–255. |
| `python_version` | Three dot-separated decimal components from the launching interpreter, each one to three ASCII digits. |
| `flags` | Empty object or a single boolean keyed by a name matching `[A-Z_][A-Z0-9_]{0,63}`. The caller selects the name and sets the child value to exactly `0` or `1`. |

Publish completed files with a hard link in the user-selected directory. This requires
filesystem support and avoids replacing a file created while the script runs. Keep the input
limit at 4096 bytes per regular file and reject duplicate keys and unknown schemas.

Use `causift diff` to compare two validated files without running either program. Report
changed exit codes, Python versions, then flags sorted by name. Treat an unrecorded flag as
unknown. Users can check a candidate explanation by inspecting the source and performing
a controlled rerun.

## Alternatives considered

- Start with dependency inventories or arbitrary environment differences. This covers more
  real projects and increases the amount of potentially sensitive evidence to classify.
- Start with traces or artifact comparison. These provide richer observations and require
  additional collection, resource, and trust boundaries.
- Start with hand-authored snapshots only. This isolates the comparison work while leaving
  collection provenance untested.

## Consequences

A failing script can supply valid evidence. A saved recording returns status `0`. Comparison
returns `0` for equal evidence and `1` for differences. Both commands use `2` for errors.
The [reference case](../../examples/README.md#first-investigation) changes the exit code from
0 to 1 and the selected flag from false to true. The control restores both values.

The caller must keep track of the script, arguments, inputs, and working directory. This
limited evidence cannot establish that two files came from the same program. Broader
provenance and sensitive configuration handling require separate decisions.

## References

- [First investigation example](../../examples/README.md#first-investigation)
- [Local recording policy](../../SECURITY.md#local-recordings)
- [Architecture overview](../architecture/README.md)
