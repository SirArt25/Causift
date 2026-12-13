# 0007 — Compare opt-in script content fingerprints

## Status

Accepted — implemented in the development checkout; not yet released.

## Context

Two runs of `app.py` produce different exit codes. Was the entry script edited between
runs? The [v1 recording](0006-first-execution-evidence.md) omits script identity. Even
a saved filename would leave that question open if a developer edited the file in place.

We want to compare the bytes observed at the entry point while keeping source text,
paths and arguments private. A digest can link runs and reveal matches to known source
files. The user must choose whether to collect it for each recording.

## Decision

Add an explicit option before the script name. The following example works in the
development checkout and requires a reader that supports v2.

```sh
causift record -o before.json --fingerprint-script app.py
# Edit app.py, then repeat the investigation.
causift record -o after.json --fingerprint-script app.py
causift diff before.json after.json
```

### Collection

Without the option, keep writing v1 and skip fingerprint reads. With the option, check
the destination as usual, then stream the readable regular entry file in fixed-size binary
chunks through SHA-256. Preserve every byte, including whitespace and line endings.
Launch the same trusted script with the usual arguments and interpreter. After any normal
exit, including a nonzero exit, reopen the script and repeat the hash before staging output.

If the first read fails, do not launch the child. If either read fails or the digests
differ, return status 2 with a sanitized diagnostic and publish no evidence. A second-read
failure cannot undo the child's side effects. Keep the existing timeout for the child
and the existing no-overwrite publication mechanism. Never silently fall back to v1.

Follow symlinks independently at each open. Check the opened descriptor for a regular
file and reject short reads or detected size changes. Matching replacement contents
are acceptable. Neither file identity nor a continuous snapshot is established.
Concurrent writes can affect a single read. Both reads are outside the child timeout.
A rename or deletion that leaves the original path unreadable fails collection.

A successful hard link commits the completed recording. Report a subsequent cleanup
failure with status 2 and explain that the recording was saved. Preserve that file.

### Recording format

For opted-in runs, write schema version 2. This synthetic example shows all required fields.

```json
{
  "schema_version": 2,
  "exit_code": 0,
  "python_version": "3.11.15",
  "flags": {},
  "script": {
    "sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
  }
}
```

Dispatch on the integer schema version. Validate v1 unchanged. For v2, keep the v1
exit code, interpreter and flag rules and require exactly one additional field, `script`.
Its only key is `sha256`, a string of exactly 64 lowercase ASCII hexadecimal digits.
Keep the 4096-byte UTF-8 input limit and reject duplicate keys at every level, extra
fields and unsupported versions. Read historical files in place without rewriting them.
Causift 0.1.0 rejects v2, so upgrade comparison tools before opting in.

### Comparison

Compare existing observations in v1 order, then append the line below when applicable.
Schema numbers select the reader and do not produce their own difference. Never execute
code or open script paths during comparison.

| Before | After | Additional output |
| --- | --- | --- |
| v1 | v1 | None |
| v1 | v2 | `script.sha256: unrecorded -> recorded` |
| v2 | v1 | `script.sha256: recorded -> unrecorded` |
| v2 | v2, equal digests | None |
| v2 | v2, different digests | `script.sha256: changed` |

A mixed pair shows a difference in evidence availability. The script content on the
unrecorded side remains unknown. Keep digests out of terminal output. Return 0 for equal
observations, 1 for any difference including availability, and 2 for invalid input.

## Alternatives considered

- Paths expose local details and can refer to changed files. Timestamps can change
  when a file is copied without editing its contents.
- Git revisions help identify committed trees but miss local edits and require a repository.
- Embedded source enables line-level comparison at the cost of disclosing code and
  potentially sensitive literals.
- Keyed hashes limit matching by outsiders but require shared key management to compare
  independent recordings. Revisit this if cross-machine sharing becomes a requirement.

## Consequences

Two full reads add I/O proportional to file size with bounded memory. Matching reads
cannot exclude a temporary substitution between them or prove which bytes Python ran.
Imports, arguments, inputs and runtime state can differ independently. A changed digest
alone cannot explain an exit code change.

Keep recordings local and delete them according to the user's retention needs. A person
with candidate source files can hash them and test for a match. Review digests before
sharing a recording. No source, path, arguments or additional environment values enter
the evidence.

### Acceptance tests

- Compare identical bytes under different names and changed bytes at the same path,
  including changes only to spaces or line endings.
- Exercise an unreadable entry file, a self-editing script and a script removed during
  execution. Verify launch behavior, sanitized errors and absence of partial recordings.
- Reject malformed, missing or duplicate digests, unexpected fields, oversized input
  and unsupported schemas. Keep default v1 output and historical fixtures unchanged.
- Exercise every comparison row through both CLI entry points. Assert ordering, exit
  status and absence of raw digests in output. Check that synthetic private source text,
  arguments and paths stay out of evidence and diagnostics.

## References

- [First investigation](../../examples/README.md#first-investigation)
- [Recording privacy policy](../../SECURITY.md#local-recordings)
- [Architecture overview](../architecture/README.md)
