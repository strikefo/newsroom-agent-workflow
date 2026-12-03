# 4. CI and branch protection

Codex reviews the code; CI proves the tests pass on a clean machine; branch protection makes the CI check required, so nothing reaches `main` with failing tests, including from an agent in a hurry. (The Codex review itself is a practice, not something GitHub can enforce; see [the loop](02-the-loop.md#why-two-models).)

## The Verify workflow

Copy [`templates/github/workflows/verify.yml`](../templates/github/workflows/verify.yml) to `.github/workflows/verify.yml` and adapt the setup and test steps to your stack. The workflow is named **Verify**; its job is **verify**, and `verify` is the check name you'll require.

Rules for the workflow:

- **Tests use fixtures.** No secrets, no live APIs, no live config. Real API behaviour is covered by fixtures saved from real responses (see doc 5). Installing dependencies still uses the network, which is fine.
- **Least privilege.** `permissions: contents: read` and `persist-credentials: false`.
- **Fast.** A short timeout and `cancel-in-progress` so a pushed fix replaces the stale run.
- **Ledger gate.** For journalism projects, commit the validator to `scripts/` and run it on `reporting/claim-ledger.csv` every time, so a missing ledger or an unapproved "publishable" claim fails the build. Projects that don't publish claims delete that step.

This repo runs the same kind of workflow on itself: [`.github/workflows/test.yml`](../.github/workflows/test.yml).

## Protect main

You need admin rights on the repository. Let the workflow run once first (open a PR or push) so GitHub knows the check name.

**Look before you change anything.** If `main` already has protection or rulesets, the command below would replace them:

```bash
gh api repos/OWNER/REPO/branches/main/protection
```

```bash
gh api repos/OWNER/REPO/rulesets
```

A "Branch not protected" error from the first, and `[]` from the second, mean there's nothing to keep. Then, for an **unprotected** branch only (replace `OWNER/REPO`):

```bash
gh api -X PUT repos/OWNER/REPO/branches/main/protection --input - <<'JSON'
{
  "required_status_checks": { "strict": true, "contexts": ["verify"] },
  "enforce_admins": true,
  "required_pull_request_reviews": null,
  "restrictions": null
}
JSON
```

- `"strict": true` means the branch must be up to date with `main` before merging.
- `enforce_admins: true` means admins can't bypass it either. That's the point: the agent works under your account.
- `required_pull_request_reviews: null` means no human approval is *required* by GitHub. If your newsroom wants that, set it here (and remember the PR author can't approve their own PR).
- If `main` is already protected, don't paste this. Edit the existing protection in the repository's **Settings → Branches** (or **Rules**) page, adding the `verify` check and leaving the rest alone.
- Whether you can protect a branch depends on your GitHub plan and whether the repo is public or private. After setting it up, confirm it actually applies: run the first command above again, or open a test PR and check that the merge button waits for `verify`.
- Changing protection is a high-risk action. Claude should show you the command and wait.

## Merging the reviewed commit, and only that

```bash
gh pr checks <number> --required --watch
```

```bash
gh pr merge <number> --squash --match-head-commit <sha-codex-reviewed>
```

`--match-head-commit` refuses the merge if the PR's latest commit has changed since the SHA you give it. If anyone (or any agent) pushed after the review, review the new head, then merge. Use the merge method your repo allows.

Never:

- `gh pr merge --admin`
- temporarily disabling protection "just for this one"
- merging with a check pending, failing or missing

If a required check is stuck, stop and look at why. If your repo uses a merge queue, the workflow also needs a `merge_group:` trigger, and the merge isn't done until the queue finishes.

## After merge

1. Watch the deploy (the project's own release process: Cloudflare, Netlify, a `git pull` on a server, whatever it is).
2. Verify the live result with a read-only check: load the page, hit the endpoint, compare a number against the source.
3. Update stale docs in a separate docs-only PR.

## If you use the desktop app

The Claude desktop app can watch a PR for you. When you turn on Auto-fix for a PR, Claude is woken on CI failures, merge conflicts and review comments, and may push fixes to the branch. It's opt-in per PR, and your branch protection still decides what can merge.
