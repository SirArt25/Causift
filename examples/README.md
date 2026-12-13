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
