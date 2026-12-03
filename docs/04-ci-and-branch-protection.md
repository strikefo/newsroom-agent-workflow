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

**First, look at what's already there** (these two only read; replace `OWNER/REPO`):

```bash
gh api repos/OWNER/REPO/branches/main/protection
```

```bash
gh api --paginate repos/OWNER/REPO/rules/branches/main
```

The first shows classic branch protection ("Branch not protected" means none). The second shows ruleset rules that apply to `main` (`[]` means none). Rulesets apply alongside classic protection; the command below doesn't touch them.

**Then, only if `main` has no classic protection yet**, set it. This `PUT` *replaces* any existing classic protection on `main`, so don't run it on a branch that already has some:

```bash
gh api -X PUT repos/OWNER/REPO/branches/main/protection --input - <<'JSON'
{
  "required_status_checks": { "strict": true, "contexts": ["verify"] },
  "enforce_admins": true,
  "required_pull_request_reviews": { "required_approving_review_count": 0 },
  "restrictions": null
}
JSON
```

- `"strict": true` means the branch must be up to date with `main` before merging.
- `enforce_admins: true` means admins can't bypass it either. That's the point: the agent works under your account.
- `required_pull_request_reviews` with a count of `0` means every change must arrive through a pull request, but no approving review is required, so a solo developer can still merge. Raise the count if your newsroom wants a second person to approve (the PR author can't approve their own PR). Setting it to `null` instead would let a commit with a passing check be pushed straight to `main`.
- If `main` is already protected, don't paste this. In the repository's **Settings → Branches** (or **Rules**) page, make sure the rules for `main` require **both** a pull request and the `verify` check, add whichever is missing, and leave the rest alone. Also check who can bypass them. "Do not allow bypassing" (or "Include administrators") being off, or a ruleset listing your account, team or role as a bypass actor, may let the account Claude works under skip the rules. What it can actually do depends on the bypass mode (some only allow bypassing through a pull request) and on everything else that applies to `main`: active rulesets all add up, but if more than one *classic* rule matches `main`, only one of them applies, not both. The rules list above doesn't show bypass settings: for each `ruleset_id` it lists, run `gh api repos/OWNER/REPO/rulesets/<ruleset_id>` and read `bypass_actors` (if that comes back empty or hidden, ask someone who can edit the ruleset). If you're unsure, check the effective rules for `main` together (the second inspection command above, plus the classic rule GitHub shows as applying to `main` in Settings), and decide with whoever owns the repo whether to keep any exemption.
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

## Reverting a bad change

Every change lands as one PR, so undoing one is another PR:

```bash
gh pr revert <number>
```

This opens a PR that undoes the merge commit (or use **Revert** on the merged PR's page). Let `verify` pass and merge it like any other PR, with no admin bypass, even in a hurry. A clean, unedited revert of already-reviewed code doesn't need a Codex review; if it has conflicts or you change it, it's a new change and goes through the normal loop.

- **Site broken right now?** Roll back on the hosting platform first (Cloudflare, Netlify and Vercel all keep previous deploys), then merge the revert so the code matches what's live. Put the rollback command in each project's `AGENTS.md` before you need it.
- **Things git can't undo:** a database migration that already ran (write its rollback step before merging; that's why migrations are high-risk), emails and posts already sent (send a correction), and wrong facts readers already saw (revert the ledger change, and treat it as an editorial correction).
- **Afterwards:** fix it on a new branch with a test that would have caught it, through the normal loop.

## If you use the desktop app

The Claude desktop app can watch a PR for you. When you turn on Auto-fix for a PR, Claude is woken on CI failures, merge conflicts and review comments, and may push fixes to the branch. It's opt-in per PR, and your branch protection still decides what can merge. For this workflow, leave GitHub auto-merge and the app's "merge when ready" option off: a pushed fix would otherwise merge before Codex has re-reviewed it. Re-review any commit a watch pushes, then merge with the reviewed SHA yourself.
