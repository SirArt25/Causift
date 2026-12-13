# Release process

Use [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) and a version of the form
`MAJOR.MINOR.PATCH`. After 1.0, increment MAJOR for breaking public changes, MINOR for compatible
features, and PATCH for compatible fixes. During 0.x, use MINOR for feature work or breaking
changes and PATCH for compatible fixes. Explain breaking changes and migration steps in the
changelog. The public contract includes documented CLI behavior and any documented stable APIs.

1. Open a release PR against `main`. Update `project.version` in `pyproject.toml`, run `uv lock`,
   and move release notes from `Unreleased` to a dated version section in `CHANGELOG.md`. Preserve
   an `Unreleased` section for upcoming changes.
2. Run the [development checks](README.md) and dependency audit. Confirm PR checks are green and
   squash the release PR.
3. Build from the exact validated release commit on `main` in a clean checkout. Verify the
   version and install both distribution types in isolated environments.

   ```sh
   uv sync --locked
   uv lock --check
   uv build --no-sources
   uv run --locked python scripts/smoke_dist.py
   uv run causift --version
   ```

4. Create an annotated `v`-prefixed tag on that commit. Example tags include `v0.1.0`,
   `v0.2.0`, and `v1.0.0`. Push the specific tag after verifying its target. For example, when
   releasing 0.1.0 from the release commit:

   ```sh
   git tag -a v0.1.0 -m "Release 0.1.0"
   git show --no-patch v0.1.0
   git push origin refs/tags/v0.1.0
   ```

5. Draft the GitHub Release against that existing tag. Attach the verified wheel and source
   distribution, add the changelog and any upgrade notes, then publish the release.
6. For future PyPI publishing, verify the package name and ownership and configure
   [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/). Use a dedicated GitHub
   Actions environment with approval, grant `id-token: write` only to the publish job, and
   publish the already verified artifacts. Test on TestPyPI before the first PyPI publication.

For 0.2.0, also check the published 0.1.0 CLI in an isolated environment against new
synthetic recordings. It should read default v1 files and reject opt-in v2 files with
status 2. Include the reader upgrade order and digest recognition risk in release notes.
