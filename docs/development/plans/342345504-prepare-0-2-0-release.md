# Prepare the Causift 0.2.0 release pull request

[Project item 342345504](https://github.com/users/SirArt25/projects/2/views/1?pane=issue&itemId=342345504)
prepares the release that introduces opt-in script fingerprints. The prerequisite
[compatibility verification](https://github.com/SirArt25/Causift/pull/11) has merged.

## Delivery

1. Branch from the latest `origin/main` as `chore/342345504-prepare-0-2-0-release`.
   Commit and push this plan and verify the remote revision before editing the release files.
2. Open a draft PR against `main` titled `chore(release): prepare Causift 0.2.0`. Link the
   project item and compatibility results. Put the release edits and verification results on
   this branch, then mark the PR ready once local checks pass.
3. Confirm `CI passed`, `Conventional PR title`, and `Dependency audit` before squash merge.
   The [publication task](https://github.com/users/SirArt25/projects/2/views/1?pane=issue&itemId=342345507)
   covers the build from the merged commit, tag, checksums, and GitHub Release.

## Release changes

- Set `project.version` to `0.2.0` and regenerate the lockfile with `uv lock`. Review the
  lockfile for unrelated dependency changes.
- Move the accumulated notes to a dated `0.2.0` section and retain `Unreleased`. Include the
  CI exit-code walkthrough. Use the intended publication date and update it before merge if
  the schedule changes.
- Point installation to GitHub Releases and use the 0.2.0 wheel, source archive, and version
  output in the README. Update example, contributor, architecture, and ADR text that describes
  fingerprints as unreleased. Keep the historical compatibility results tied to their builds.
- Explain that readers must upgrade before users enable `--fingerprint-script`. Default
  recordings use v1, existing recordings need no conversion, and 0.1.0 rejects v2. Treat the
  digest as sensitive because it can identify known source. Matching reads cannot establish
  which bytes Python executed.

## Verification

- Run the [development checks and Python 3.11 dependency audit](../README.md). Smoke-test
  the wheel and source archive in isolated environments. Verify `causift --version` and
  `python -m causift --version` report `causift 0.2.0` from both distributions.
- Rerun the [compatibility matrix](342345500-recording-compatibility.md) against the 0.2.0
  wheel and the verified published 0.1.0 wheel. Check that the old reader accepts v1 and
  rejects v2 with status 2, and that the new reader accepts historical v1 and reports missing
  fingerprints in both directions with status 1. Keep the synthetic recordings local and
  report only sanitized results.
- Verify changed documentation links and examples, review the complete diff, and record
  local results and hosted checks separately.

## Local results on 2026-12-15

On Linux with uv 0.13.15 and CPython 3.13.12, the lockfile check, locked sync, Ruff, mypy,
pre-commit, and whitespace checks passed. All 130 tests passed with 100% statement and
branch coverage. The locked dependency audit on CPython 3.11.16 found no known vulnerabilities.
Local documentation links and the first investigation, fingerprint comparison, guided
investigations, and CI walkthrough passed, including the CI error exit.

Built both 0.2.0 distributions from `fd8b5b13c39ff8593db7c3b589f2400c83dacfd93892bea8c311b5d683f2e404`.
Both passed `scripts/smoke_dist.py` in separate environments and reported `causift 0.2.0`
through both CLI entry points. The 0.2.0 wheel SHA-256 was
`e8ab25e57fd549bb0dc085337c13b6a192c945131527aeb83fdb7baa6bbc3c15`.

Verified the published 0.1.0 wheel against its `SHA256SUMS` and reran all eight
[compatibility scenarios](342345500-recording-compatibility.md#compare-with-both-entry-points)
with both entry points. All 16 comparisons matched the expected exit codes and messages.
The recordings matched their expected schemas and stayed unchanged during the tests. The
temporary recordings and environments were removed after verification.
