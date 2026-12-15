# Recording compatibility for Causift 0.2.0

Verify that users can upgrade the reader before enabling script fingerprints. The
[release checklist](../releases.md) calls for testing the published 0.1.0 reader against
new recordings. The distribution smoke test exercises each build in isolation.

## Prepare the two installations

Use Bash on Linux with GitHub CLI, uv, CPython 3.13 and GNU coreutils. Start in a clean
checkout of the candidate revision. Use a private temporary directory on a filesystem
with hard-link support. The original development build reported 0.1.0 before the version
bump. Keep the wheels in separate directories and identify them by revision and SHA-256.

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

Run the rows in table order. Capture each exit status because differences return 1
and a v2 file must cause the released reader to exit with 2. Compare the printed
messages with the expected results below.

```bash
while read -r reader before after expected; do
  printf '%s %s -> %s\n' "$reader" "$before" "$after"
  status=0
  "$reader/bin/causift" diff "$before.json" "$after.json" || status=$?
  test "$status" -eq "$expected"
  status=0
  "$reader/bin/python" -m causift diff "$before.json" "$after.json" || status=$?
  test "$status" -eq "$expected"
done <<'CASES'
released A B 0
released A C 2
released C A 2
candidate A B 0
candidate A C 1
candidate C A 1
candidate C D 0
candidate B C 1
CASES
sha256sum --check initial.sha256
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

Confirm all four checksums still match after the comparisons. Remove the temporary
directory after recording sanitized results. If any check fails, record the case,
investigate the discrepancy and rerun the matrix after correcting it. Keep the release
check open until both entry points pass every row.

## Results on 2026-12-15

All 16 comparisons passed on Linux with CPython 3.13.12 and uv 0.13.15. Each entry
point returned the statuses below and matched the expected messages. The released
reader rejected the additional v2 field on the correct side in TC-02 and TC-03.
The candidate reported only the availability change in TC-05, TC-06 and TC-08.

| Observed exit | TC-01 | TC-02 | TC-03 | TC-04 | TC-05 | TC-06 | TC-07 | TC-08 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `causift` | 0 | 2 | 2 | 0 | 1 | 1 | 0 | 1 |
| `python -m causift` | 0 | 2 | 2 | 0 | 1 | 1 | 0 | 1 |

| Build | Git commit | Wheel SHA-256 |
| --- | --- | --- |
| [v0.1.0](https://github.com/SirArt25/causift/releases/tag/v0.1.0) | `45d9bf2a6c39dc744d6a4aba4fa2c58584115e115fc36efd28463dc34841fde2` | `b06200fbe0f4193a411d665fd611bd273ae53c2e852649d933ee1633b9dfe06f` |
| Development candidate | `8ac8f3a921b2e1af3cca1480cb4a43f0f6b17775ba3a778d8908442e29b571a7` | `f05fba4001744cad11c5364945ff20f2f0a71e8622e216f5149184293624eef4` |

- [x] Verified the published wheel against SHA256SUMS and installed both builds separately.
- [x] Confirmed that 0.1.0 accepts default v1 files and rejects opt-in v2.
- [x] Confirmed that the candidate reads historical v1 and reports both availability changes.
- [x] Verified each recording against its schema, checked for sensitive output and
  confirmed all four files remained unchanged. No recordings are attached.

These results cover the development build above. Repeat the checks if the reader or
writer changes before the release.
