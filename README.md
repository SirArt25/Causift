# Causift

**Execution Difference Debugger**

**Find what changed. Understand why.**

Causift's mission is to make software execution differences observable, understandable, and
actionable. When one run succeeds and another fails, the relevant change might be in the inputs,
configuration, dependencies, environment, or runtime behavior. That evidence is often scattered
across logs, machines, and artifacts. Causift aims to bring it together for investigation.

## Development status

Causift 0.1.0 records and compares two Python script runs. Causift saves the
interpreter version, exit code, and one optional boolean environment setting in local JSON.
The CLI reports observed changes. Equal observations do not establish identical executions.

The current checkout also supports opt-in entry-script fingerprints and guided investigations,
listed under [Unreleased](CHANGELOG.md#unreleased). Its package version is still 0.1.0;
the fingerprint examples below require the checkout rather than the released distribution.

Planned capabilities include:

- Comparing environments, dependencies, and configuration provenance.
- Detecting runtime divergence, performance regressions, and changes to side effects or artifacts.
- Investigating plausible causes with supporting evidence and human-readable or machine-readable
  reports.

Python is the initial implementation language. The project follows an open-core model with an
Apache 2.0 community edition. Any future commercial enterprise capabilities would be maintained
separately.

## Install the first release

Download the wheel or source archive and `SHA256SUMS` from the
[v0.1.0 release](https://github.com/SirArt25/Causift/releases/tag/v0.1.0).
Check the downloaded file against its SHA-256 digest. In the download directory, create
an isolated environment with CPython 3.11–3.14.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install ./causift-0.1.0-py3-none-any.whl
causift --version
causift --help
python -m causift --version
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. To build from source,
use `python -m pip install ./causift-0.1.0.tar.gz` in place of the wheel installation.
Both version commands should print `causift 0.1.0`.

Run only trusted scripts. Use a private directory with hard-link support. The timeout
covers the direct Python process. Recordings omit script identity and arguments.
Review the [local recording policy](SECURITY.md#local-recordings) before sharing files.

## Local setup from a checkout

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.13.13 or newer and use
CPython 3.11 through 3.14. From the repository root:

```sh
uv sync --locked
uv run causift --help
uv run causift --version
uv run python -m causift --help
```

The version command prints `causift 0.1.0`.

## Try your first investigation

The [sample validator](examples/first_investigation.py) checks a record that has a name but
lacks a label. Run it twice, enabling the label requirement on the second run.

```sh
uv run causift record -o before.causift.json --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=0 examples/first_investigation.py
uv run causift record -o after.causift.json --flag CAUSIFT_EXAMPLE_REQUIRE_LABEL=1 examples/first_investigation.py
uv run causift diff before.causift.json after.causift.json
```

```text
exit_code: 0 -> 1
flags.CAUSIFT_EXAMPLE_REQUIRE_LABEL: false -> true
```

Both recordings succeed. The script rejects the record on its second run. The comparison exits with
status `1` to signal differences, `0` for equal evidence, or `2` on error. Choose new output
names for repeat runs. See the [walkthrough](examples/README.md#first-investigation) for a
control run and instructions for your own scripts.

In CI, [handle diff exit codes](examples/README.md#handle-diff-exit-codes-in-ci) to keep
an expected difference from stopping a shell step running with `set -e`.

## Compare entry-script contents (unreleased checkout)

With the development checkout, use `--fingerprint-script` before the script name on both
runs. Default recordings remain v1. Upgrade readers before opting in because the released
0.1.0 CLI rejects v2. Existing recordings need no conversion.

```sh
uv run causift record -o first.causift.json --fingerprint-script app.py
# Edit app.py and run again.
uv run causift record -o second.causift.json --fingerprint-script app.py
uv run causift diff first.causift.json second.causift.json
```

`script.sha256: changed` indicates different observed bytes. A mixed pair reports
`script.sha256: unrecorded -> recorded` or the reverse. Both differences return 1.
A digest can identify known source. Matching reads cannot prove what Python executed.
See the [second investigation](examples/README.md#second-investigation) and
[privacy guidance](SECURITY.md#script-fingerprints).

## Investigate harder cases (unreleased checkout)

Why do two failed imports show exactly the same diff? Can a successful retry silently
inflate a total? Run all three [guided investigations](examples/README.md#deep-investigations)
from the checkout root.

```sh
uv run python examples/deep_investigations.py
```

Compare the **strict only** rows to see which failure requires a code change as well as a
flag change. In the retry case, the recorded evidence matches even as the total rises from
600 to 800. The demo checks the sample programs' reports separately and explains each result.

## Contributing

Read [the contribution guide](CONTRIBUTING.md), [architecture notes](docs/architecture/README.md),
and [code of conduct](CODE_OF_CONDUCT.md). Use GitHub issues for bugs and proposals. Report
vulnerabilities through the private channel in [SECURITY.md](SECURITY.md).

For work in this repository, start with [AGENTS.md](AGENTS.md) for the code map and behavior
contracts, the [development guide](docs/development/README.md) for checks, and
[architecture decisions](docs/adr/README.md) for the evidence formats and project conventions.

## License

The community edition is licensed under the [Apache License 2.0](LICENSE).
