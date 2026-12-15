# Changelog

This file tracks notable changes to Causift. It follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-15

### Added

- Opt-in entry-script SHA-256 fingerprints with `record --fingerprint-script`.
- Strict v2 evidence and comparison with historical v1 recordings. Upgrade readers to 0.2.0
  before opting in because 0.1.0 rejects v2. Default recordings remain v1 and existing
  recordings need no conversion. Treat digests as sensitive because they can identify known
  source. See the [fingerprint privacy guidance](SECURITY.md#script-fingerprints).
- A [second investigation](examples/README.md#second-investigation) with a controlled rerun.
- Three [guided investigations](examples/README.md#deep-investigations) that use controlled
  reruns to distinguish identical diffs and expose a duplicate transaction.
- A [CI walkthrough](examples/README.md#handle-diff-exit-codes-in-ci) for handling `diff` exit codes.

### Changed

- CLI parsing errors omit rejected argument values.

## [0.1.0] - 2026-12-12

### Added

- Support for CPython 3.11–3.14 with no runtime dependencies.
- Strict validation of local v1 JSON recordings up to 4096 bytes. Recordings exclude
  script paths, arguments, standard streams and unrelated environment values.
- Initial Python package and CLI with help and version output.
- `causift record` runs a trusted Python script and saves local JSON evidence. `causift diff`
  reports changes in exit status, Python version, and an optional boolean environment setting.
- A [first investigation](examples/README.md#first-investigation) with a controlled rerun.
- Contributor documentation, architecture decision records, and automated quality and security
  checks.
