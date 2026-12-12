# Changelog

This file tracks notable changes to Causift. It follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Initial Python package and CLI with help and version output.
- `causift record` runs a trusted Python script and saves local JSON evidence. `causift diff`
  reports changes in exit status, Python version, and an optional boolean environment setting.
- A [first investigation](examples/README.md#first-investigation) with a controlled rerun.
- Contributor documentation, architecture decision records, and automated quality and security
  checks.
