# GitHub repository settings

These are maintainer setup steps for [SirArt25/Causift](https://github.com/SirArt25/Causift).

## Pull requests and community features

1. Open **Settings → General → Pull Requests**. Enable squash merging and select
   **Pull request title and description** as the default squash commit message. Disable merge
   commits and rebase merging. Enable **Automatically delete head branches**.
2. Enable **Allow auto-merge** after required checks are established, if useful. Keep **Issues**
   enabled and enable **Discussions** for open-ended questions. Use **Projects** when the work
   needs a board.
3. Under **Settings → Advanced Security**, enable **Private vulnerability reporting** and
   **Dependabot alerts**. Enable Dependabot security updates to receive remediation PRs.
   Verify that **Secret scanning** and **Push protection** remain enabled where available.
   Confirm the security advisories page displays the private reporting button for contributors.

GitHub documents [squash merging](https://docs.github.com/en/enterprise-cloud%40latest/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests)
and [private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository).

## Verify the hosted checks first

Run a PR against `main` after the workflows are available. Approve fork workflow runs
only after reviewing their changes. Verify the CI matrix, packaging, dependency audit, and PR
title checks. Edit the title from valid to invalid and back again to verify the check reruns
without a new commit. Record the successful check run names using the PR Checks tab or
`gh pr checks <number> --repo SirArt25/Causift`.

The configured check job names are `CI passed`, `Conventional PR title`, and
`Dependency audit`. The first depends on the full test matrix and the quality and packaging job.
Select the names GitHub actually reports after seeing successful runs. Wait for that verification
before enabling required checks.

## Protect main

1. Open **Settings → Rules → Rulesets → New branch ruleset**. Name it `main-protection` and target
   the default branch. Set enforcement to **Active** when the maintainer is ready.
2. Enable **Restrict deletions**, **Block force pushes**, and **Require linear history**.
3. Enable **Require a pull request before merging** and **Require conversation resolution
   before merging**. Start with zero required approving reviews and leave the bypass list empty.
4. Enable **Require status checks to pass** and add the three verified checks. Choose
   **GitHub Actions** as the expected source where GitHub offers it. When enforcing up-to-date
   branches, confirm that updating a branch reruns the checks before merge.
5. When an additional maintainer can review consistently, raise required approvals to one.
   Verify another eligible reviewer can approve a single maintainer’s PR before increasing it.

GitHub documents [branch rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository)
and [required check behavior](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks).
