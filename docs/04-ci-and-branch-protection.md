# 4. CI and branch protection

Codex reviews the code; CI proves the tests pass on a clean machine; branch protection makes both unskippable. Together they mean nothing reaches `main` that wasn't reviewed and tested, including by an agent in a hurry.

## The Verify workflow

Copy [`templates/github/workflows/verify.yml`](../templates/github/workflows/verify.yml) to `.github/workflows/verify.yml` and adapt the setup and test steps to your stack.

Rules for the workflow:

- **Offline.** No secrets, no calls to live APIs, no live config. Real API behaviour is covered by fixtures saved from real responses (see doc 5).
- **Least privilege.** `permissions: contents: read` and `persist-credentials: false`.
- **Fast.** A short timeout and `cancel-in-progress` so a pushed fix replaces the stale run.
- **Ledger gate.** For journalism projects, a step that runs the claim-ledger validator, so an unapproved "publishable" claim fails the build.

This repo runs the same kind of workflow on itself: [`.github/workflows/test.yml`](../.github/workflows/test.yml).

## Protect main

After the workflow has run once (so GitHub knows the check name), require it. Replace `OWNER/REPO`:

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

- `contexts` is the **job** name from the workflow (`verify`).
- `enforce_admins: true` means you can't bypass it either. That's the point: the agent works under your account.
- Branch protection on **private** repos needs a paid GitHub plan; on a free plan use a public repo or a repository ruleset.
- Changing protection is a high-risk action. Claude should show you the command and wait.

## Merging the reviewed commit, and only that

```bash
gh pr merge <number> --squash --match-head-commit <sha-codex-reviewed>
```

If anyone (or any agent) pushed after the review, the SHA won't match and the merge is refused. Re-review the new head, then merge.

Never:

- `gh pr merge --admin`
- temporarily disabling protection "just for this one"
- merging with a check pending, failing or missing

If a required check is stuck, stop and look at why.

## After merge

1. Watch the deploy (the project's own release process: Cloudflare, Netlify, a `git pull` on a server, whatever it is).
2. Verify the live result with a read-only check: load the page, hit the endpoint, compare a number against the source.
3. Update stale docs in a separate docs-only PR (no Codex pass needed).

## If you use the desktop app

The Claude desktop app can watch a PR for you and wake Claude on CI failures, merge conflicts or review comments (Auto-fix). That replaces polling. It still won't merge without you if the change is high-risk.
