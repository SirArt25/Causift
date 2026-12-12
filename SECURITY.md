# Security policy

## Supported versions

Causift is in pre-release development. Maintainers triage security reports against the current
`main` branch. Once published releases exist, the latest released minor line receives security
fixes in its latest patch unless a release note explicitly extends coverage. Older versions
should upgrade to the latest supported release.

## Report a vulnerability privately

Use **Report a vulnerability** on the
[Causift Security Advisories page](https://github.com/SirArt25/Causift/security/advisories).
If the button is unavailable, use a private contact method listed by the
[repository maintainer](https://github.com/SirArt25), if one is available, and request a secure
channel before sharing details. Keep vulnerability details, proof-of-concept material, and any
affected data out of public issues, pull requests, discussions, and comments.

Include the affected version or Git revision, impact, prerequisites, and the smallest
reproduction using synthetic or sanitized data. Keep credentials, tokens, and private
execution artifacts out of the report. Maintainers will coordinate triage, remediation, and
the disclosure timeline through the private report. Give maintainers time to investigate and
agree on a disclosure date before publishing details.

## Local recordings

Run only scripts you trust. The script inherits your working directory, environment, and
account permissions. It can access files and the network. The timeout covers the direct
Python process. Processes started by the script may continue independently.

The v1 JSON contains a schema version, the process exit code, the Python version, and the
name and boolean value of an optional flag you supply. Choose a non-sensitive name. Script
arguments, paths, stdout, stderr, and unrelated environment values are excluded. Causift
keeps the evidence local and sends no telemetry.

Choose a private local directory with hard-link support. Causift stages the recording there
and publishes it under a new filename after the child exits. Existing files are protected
against replacement. You control retention by deleting these files. Review contents before
sharing. The `diff` command reads up to 4096 bytes of UTF-8 JSON per file plus one byte to
detect oversize input. It rejects unknown fields, duplicate keys, and unsupported schemas.
It never runs programs described in input files.

## Requirements for execution data handling

- Minimize collected environment data. Persist only explicitly selected fields, and redact
  sensitive values before they reach storage, logs, output, or reports.
- Keep credentials and tokens out of recordings and diagnostics. Handle sensitive configuration
  separately from ordinary evidence and apply the same protections to derived output.
- Store execution data locally by default. Require informed, explicit opt-in before any
  telemetry or external transfer. Explain what leaves the machine and how to disable it.
- Treat snapshots and artifacts as untrusted inputs. Validate schemas and versions,
  bound resource use, confine extraction paths, and reject unsafe or malformed content.
  Viewing or importing an artifact must never execute embedded content.
- Document retention defaults, storage locations, and deletion controls. Let users remove
  local execution data and define retention appropriate to its sensitivity.
- Validate these controls using synthetic evidence. Keep live credentials and real execution
  data out of repository fixtures and CI.

See the [development security checks](docs/development/README.md#dependency-audit) and
[GitHub configuration guide](docs/governance/github-settings.md).
