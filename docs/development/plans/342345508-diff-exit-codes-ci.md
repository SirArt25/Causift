# Handle Causift diff exit codes in CI

[Project item 342345508](https://github.com/users/SirArt25/projects/2/views/1?pane=issue&itemId=342345508)
asks how a CI job can continue after an expected difference while still failing on an
invalid recording. Use the existing v1 CLI and the [sample validator](../../../examples/first_investigation.py).
Keep the CLI, recording formats, dependencies, and CI workflows unchanged.

## Delivery

1. Create `docs/342345508-diff-exit-codes-ci` from the latest `origin/main`. Commit this
   plan and the ticket workflow in [AGENTS.md](../../../AGENTS.md), push the branch, and
   verify the remote commit before implementation.
2. Add `examples/ci_diff.sh` and a walkthrough in the [examples guide](../../../examples/README.md).
   Link to the walkthrough from the [README](../../../README.md).
3. Record verification results here. Review the diff, commit the implementation separately,
   push it to the same branch, and verify the remote commit. Leave the branch ready for review.

## Acceptance criteria

- [ ] Run the shell example with `set -eu`. Capture each comparison's status immediately
  with `status=0` and `causift diff ... || status=$?`.
- [ ] Record a baseline and a control with the label requirement off, then a changed run
  with it on. Handle statuses 0 and 1 explicitly and continue after both.
- [ ] With `--invalid`, compare against an invalid synthetic file. Preserve the diagnostic
  and propagate the error status. Explain why `|| true` would hide failures.
- [ ] Explain how `record` can succeed when the child exits 1.
- [ ] Use a private temporary directory, remove it on exit, and explain how to keep
  recordings out of published CI artifacts.

## Verification

Run from the checkout root on a filesystem with hard-link support.

```sh
uv sync --locked
sh -n examples/ci_diff.sh
uv run --locked sh examples/ci_diff.sh
status=0
uv run --locked sh examples/ci_diff.sh --invalid || status=$?
test "$status" -eq 2
uv run --locked pytest tests/e2e/test_cli.py
uv run --locked pre-commit run --all-files
git diff --check
```

Confirm that the default invocation handles both comparisons and exits 0. Repeat it to
check for filename collisions. Verify cleanup after success and error using an isolated
`TMPDIR`. Check local links and review the staged changes for unrelated files and secrets.
