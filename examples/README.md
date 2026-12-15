# Examples

## First investigation

**Milestone 1** covers a reproducible question. Why did the same validation script accept a
record in one run and reject it in another?

From the checkout root, install the project and run the same script twice. The only input
you change is the label requirement.

```sh
uv sync --locked
uv run causift record -o before.causift.json --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=0 examples/first_investigation.py
uv run causift record -o after.causift.json --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=1 examples/first_investigation.py
uv run causift diff before.causift.json after.causift.json
```

Both `record` commands return `0` when they save a file. Open each JSON file to inspect its
contents. The Python versions match. The comparison prints the two differences and exits
with status `1`.

```text
exit_code: 0 -> 1
flags.CAUSIFT_EXAMPLE_REQUIRE_LABEL: false -> true
```

The setting is a candidate explanation. Check [the script](first_investigation.py) to see
how it works. The sample has no label. With the requirement enabled, the validation condition
rejects it. Test that explanation by switching the setting back.

```sh
uv run causift record -o control.causift.json --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=0 examples/first_investigation.py
uv run causift diff before.causift.json control.causift.json
```

The control exits with code `0`. The comparison prints `No differences in recorded evidence.`
and also returns `0`. These checks run through both CLI entry points in
[the end-to-end test](../tests/e2e/test_cli.py).

## Handle diff exit codes in CI

With `set -e`, a standalone `causift diff` can stop a CI step on an expected difference.
Capture the status immediately so the job can decide how to handle it. With `causift`
on `PATH` and two recording paths in `before` and `after`, use this in a shell step.

```sh
set -eu
status=0
causift diff "$before" "$after" || status=$?
case "$status" in
    0) echo "Recorded evidence matches." ;;
    1) echo "Recorded evidence differs." ;;
    *) exit "$status" ;;
esac
```

Reset `status` before each comparison. The shell runs the right side of `||` only when
`diff` exits nonzero. This lets the step continue on a difference (1) and pass errors
such as invalid evidence (2) back to CI. Using `|| true` would hide those errors.

Run the [complete example](ci_diff.sh) from the checkout root with a POSIX shell and
`mktemp`. It repeats the first investigation using a fresh private directory.

```sh
uv run --locked sh examples/ci_diff.sh
```

All three `record` commands return 0 because each saved a recording. The validator exits
1 when it requires a label, and Causift saves that child status in `exit_code`. The first
comparison matches the control (0). The second reports the changed exit code and flag (1).
The example handles both and exits 0.

To exercise the error path, run this command separately. It intentionally exits 2.

```sh
uv run --locked sh examples/ci_diff.sh --invalid
```

After the two comparisons, the example compares the baseline against `{}`, which lacks
the required evidence fields. The CLI prints an error for the second file on standard error.

Keep `TMPDIR` on a private local filesystem with hard-link support outside the job's
artifact and cache paths. The example removes its directory on exit. Publish only
explicitly selected reports and exclude recordings even if a job is interrupted.
See [local recording guidance](../SECURITY.md#local-recordings).

## Second investigation

From the checkout root, start with a fresh private directory. The setup refuses to reuse
an existing directory. The [sample](second_investigation.py) compares a score of 70
with a threshold of 60.

```sh
uv run python -c "from pathlib import Path; import shutil; Path('.causift').mkdir(mode=0o700); shutil.copyfile('examples/second_investigation.py', '.causift/app.py')"
uv run causift record -o .causift/before.json --fingerprint-script .causift/app.py
```

In the working copy `.causift/app.py`, change only `minimum_score = 60` to
`minimum_score = 80`. Keep the interpreter and inputs fixed.

```sh
uv run causift record -o .causift/after.json --fingerprint-script .causift/app.py
uv run causift diff .causift/before.json .causift/after.json
```

Both recordings succeed. The comparison exits 1.

```text
exit_code: 0 -> 1
script.sha256: changed
```

Inspect the condition. The score now falls below the threshold. Restore the original
bytes in the working copy to check that explanation.

```sh
uv run python -c "import shutil; shutil.copyfile('examples/second_investigation.py', '.causift/app.py')"
uv run causift record -o .causift/control.json --fingerprint-script .causift/app.py
uv run causift diff .causift/before.json .causift/control.json
```

The control prints `No differences in recorded evidence.` and exits 0. The condition
and controlled rerun support the explanation. The digest alone cannot identify a line
or explain the failure. Identical bytes under different names match. Even whitespace,
encoding or line ending edits can change the digest. Imports and inputs remain unobserved.

If only one side has a fingerprint, the comparison reports availability and exits 1.
The other side's contents remain unknown. A failed read or mismatched observations
return 2 without publishing evidence. See [fingerprint privacy](../SECURITY.md#script-fingerprints).

## Deep investigations

Run three synthetic data-processing failures in one command from the checkout root.
The [demo](deep_investigations.py) uses opt-in fingerprints introduced in Causift 0.2.0.

```sh
uv run python examples/deep_investigations.py
```

To repeat a single investigation, select its name.

```sh
uv run python examples/deep_investigations.py --case misleading
uv run python examples/deep_investigations.py --case interaction
uv run python examples/deep_investigations.py --case silent
```

### Two identical diffs, two explanations

Both customer imports start failing after an edit and a change to strict validation.
In each case `causift diff` prints the same three observations.

```text
exit_code: 0 -> 1
flags.CAUSIFT_EXAMPLE_STRICT: false -> true
script.sha256: changed
```

Would reverting the edit alone restore the import? Look at **strict only**. This run keeps
strict validation enabled and restores the original [importer](import_customers.py).

| Run | Script | Strict | `misleading` | `interaction` |
| --- | --- | --- | --- | --- |
| Before | Original | Off | Accepted | Accepted |
| After | Edited | On | Missing ID | Duplicate ID |
| Edit only | Edited | Off | Accepted | Accepted |
| **Strict only** | Original | On | **Missing ID** | **Accepted** |
| Repaired input | Edited | On | Accepted | Accepted |

- **Misleading edit.** Bob's ID is missing. Both versions reject the batch in strict mode
  before reaching the duplicate check. Changing `set` to `frozenset` there is incidental.
- **Interaction.** Alice has ID `ABC123` and Bob has `abc123`. Lowercasing makes them equal.
  Only the edited script with strict validation enabled rejects the batch. Check whether IDs
  should be case-sensitive before choosing how to handle collisions.

The last run changes only Bob's ID to `DEF456` compared with the failing run. Both imports
then succeed with the edited script and strict validation enabled.

### A successful retry with a wrong total

The [transaction script](total_transactions.py) sums three deliveries of 100, 200 and 300.
A retry delivers the second transaction again. All runs exit 0, and Causift reports
`No differences in recorded evidence.` between the first two runs.

The demo independently sums one amount per transaction ID and compares that expected 600
with the script's output. The retry raises the total to 800. Removing just the repeated
delivery restores 600. To avoid double counting identical retries, count each ID once.

### What the demo verifies

- Causift records each run with `--fingerprint-script` and compares the before and after
  recordings. The exit column comes from the recordings. The input rows, importer reports
  and transaction totals come from the examples and stay outside Causift evidence.
- The demo checks the controlled reruns before giving its explanation. It exits 0 when the
  selected examples reproduce their expected behavior, including intentional failures,
  1 for an unexpected result or execution error, and 2 for invalid arguments.
- Each investigation uses a fresh private temporary directory with hard-link support.
  The demo removes its working scripts, inputs, reports and recordings on exit. It leaves
  the checkout examples unchanged.

## Investigate your own Python script

```text
causift record -o FILE [--flag NAME=0|1] [--timeout SECONDS] [--fingerprint-script] SCRIPT [ARG ...]
causift diff BEFORE AFTER
```

- Run a trusted, non-interactive script with the same interpreter, working directory, and
  environment as Causift. Put all Causift options before the script. Subsequent arguments
  go to the script. The script receives empty standard input and Causift discards its output.
- Optionally set one non-sensitive environment flag for the child. Use up to 64 uppercase ASCII
  letters, digits, or underscores, starting with a letter or underscore. The child receives
  the string `0` or `1`. Causift saves a boolean. Omitting the option records an empty
  `flags` object, even if the variable exists in your environment.
- Keep track of which script and inputs you used. The files omit this information. A flag
  marked `unrecorded` has an unknown value for that run. Equal files mean the recorded
  observations match.
- Use a new path in an existing local directory that supports hard links. The default timeout
  is 30 seconds. Set an integer from 1 to 86400 to change it. A launch failure, timeout, or
  abnormal termination leaves the destination unwritten.
- Both commands report errors with status `2`. Delete the files when finished. The repository
  ignores `*.causift.json` and `.causift/`. See [data handling](../SECURITY.md#local-recordings)
  and [the v1 format](../docs/adr/0006-first-execution-evidence.md).
