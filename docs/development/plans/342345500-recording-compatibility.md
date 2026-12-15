# Recording compatibility for Causift 0.2.0

Verify that users can upgrade the reader before enabling script fingerprints. The
[release checklist](../releases.md) calls for testing the published 0.1.0 reader against
new recordings. The distribution smoke test exercises each build in isolation.

## Prepare the two installations

Use Bash on Linux with GitHub CLI, uv, CPython 3.13 and GNU coreutils. Start in a clean
checkout of the candidate revision. Use a private temporary directory on a filesystem
with hard-link support. The development build still reports 0.1.0, so keep the wheels
in separate directories and identify them by revision and SHA-256.

```bash
set -eu
test -z "$(git status --porcelain)"
git rev-parse HEAD 'v0.1.0^{}'
work=$(mktemp -d)
gh release download v0.1.0 -R SirArt25/causift -D "$work" \
  -p SHA256SUMS -p causift-0.1.0-py3-none-any.whl
(cd "$work" && sha256sum --check --ignore-missing SHA256SUMS)
uv build --no-sources --out-dir "$work/dist"
cd "$work"
unset PYTHONPATH
sha256sum ./*.whl dist/*.whl
uv venv --python 3.13 released
uv venv --python 3.13 candidate
uv pip install --python released/bin/python --no-index ./*.whl
uv pip install --python candidate/bin/python --no-index dist/*.whl
released/bin/python --version
candidate/bin/python --version
```

## Record one synthetic script

Keep the interpreter patch version, script bytes, arguments and flags identical. Each
record command must return 0. A and B must use schema 1 with no `script` field. C and D
must use schema 2 with matching fingerprints. Check these locally without printing digests.

```bash
printf 'raise SystemExit(0)\n' > sample.py
released/bin/causift record -o A.json sample.py
candidate/bin/causift record -o B.json sample.py
candidate/bin/causift record -o C.json --fingerprint-script sample.py
candidate/bin/causift record -o D.json --fingerprint-script sample.py
sha256sum A.json B.json C.json D.json > initial.sha256
```

## Compare with both entry points

For each row, use the indicated installation and file order. For example, run TC-05
as follows. Capture the status immediately because differences return 1.

```bash
status=0
candidate/bin/causift diff A.json C.json || status=$?
test "$status" -eq 1
status=0
candidate/bin/python -m causift diff A.json C.json || status=$?
test "$status" -eq 1
```

| Case | Reader | Before | After | Expected exit | Expected result |
| --- | --- | --- | --- | --- | --- |
| TC-01 | released | A | B | 0 | Equal |
| TC-02 | released | A | C | 2 | Reject after |
| TC-03 | released | C | A | 2 | Reject before |
| TC-04 | candidate | A | B | 0 | Equal |
| TC-05 | candidate | A | C | 1 | Unrecorded to recorded |
| TC-06 | candidate | C | A | 1 | Recorded to unrecorded |
| TC-07 | candidate | C | D | 0 | Equal |
| TC-08 | candidate | B | C | 1 | Unrecorded to recorded |

- Equal comparisons print `No differences in recorded evidence.`
- Mixed comparisons print only `script.sha256: unrecorded -> recorded` or
  `script.sha256: recorded -> unrecorded`. The missing observation tells us nothing
  about the script bytes on that side.
- Rejections have empty stdout and identify the invalid side on stderr. All other
  comparisons have empty stderr. Keep paths, source and raw digests out of diagnostics.

Run `sha256sum --check initial.sha256` after all comparisons. Remove the temporary
directory after recording sanitized results. If any check fails, record the case,
investigate the discrepancy and rerun the matrix after correcting it. Keep the release
check open until both entry points pass every row.

## Completion checklist

- [ ] Verify the published wheel and install both builds separately.
- [ ] Confirm the old reader accepts the candidate's default files and rejects v2.
- [ ] Confirm the candidate reads historical v1 and reports both availability changes.
- [ ] Record revisions, wheel hashes and all 16 outcomes without attaching recordings.
