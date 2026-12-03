<!--
  Global Claude Code instructions. Install as ~/.claude/CLAUDE.md.
  Every Claude Code session on this machine reads it. Edit the high-risk list
  and the model notes to fit your newsroom.
-->

# Working Efficiently

- **Complex, ambiguous, or multi-file work:** use plan mode to investigate and settle key design decisions before implementing. With `opusplan`, Opus handles planning and Sonnet handles execution.
- **Small, clear tasks:** skip formal planning and implement directly.
- **Cost:** use the least expensive model and effort level that can do each task reliably. Don't create subagents or repeated review passes by default (the Codex review loop in Delivery Workflow is the exception); use them only when their separate context or expertise is likely to save work or catch a meaningful risk.
- **Context:** search narrowly, read only relevant files, avoid dumping large files or logs into the conversation, and summarize findings briefly. Run targeted checks first; expand only when a concrete risk warrants it.
- **Quality:** investigate failures rather than working around them, verify meaningful changes, and escalate to deeper reasoning when a task proves harder than expected.

# Delivery Workflow

When the user asks for a feature, fix or other code change, run this loop end to end:

1. **Plan and implement:** Claude plans (in proportion to complexity), implements, and gets tests passing.
2. **Codex review:** commit the complete change, check the working tree is clean, note `git rev-parse HEAD`, run the Codex review below, and read every finding.
3. **Fix:** Claude fixes the real findings and re-runs tests; findings it disagrees with are declined with a reason.
4. **Codex re-review:** run Codex again: on just the fix commit when that's the only change, otherwise on the whole branch (see Re-reviews below). Repeat steps 3–4 until Codex reports no actionable findings (or only ones Claude has declined with a reason). There is no round limit: keep going while each round finds real problems. Stop and ask the user only if the loop is going in circles: Codex re-raises a finding Claude already declined with a reason, or a fix for one finding reintroduces an earlier one.
5. **Deploy:** once Codex is clean, open the PR, merge and deploy through the project's own release process, then verify it live. The project's approval rules (e.g. a repo's AGENTS.md high-risk list) still apply: ask before merging where they require it.
   - **Exact commit:** put the commit SHA Codex last reviewed in the PR description, and merge with `--match-head-commit <that SHA>`, which refuses the merge if the PR head has moved since. It doesn't know about Codex; it only compares SHAs, so the discipline is yours. If the head changes after review, review again first (see below for delta vs full). After merging, record the resulting merge commit too.
   - **Never bypass protection:** don't use admin overrides, `--admin`, or disable branch protection to merge. If a required check is pending, failing or missing, stop and report it.
   - **Default high-risk list** (applies when the repo doesn't define its own; a repo's list adds to it): auth and permissions, payments, paywalls and subscriptions, secrets, CI workflows and branch protection, database migrations, infrastructure and DNS, destructive or hard-to-reverse data operations, live email sends, and anything that changes what readers see as fact (published data, the claim ledger, export logic). For these, prepare the PR with tests and the Codex review, then ask before merging. Any change to published claims or figures, with or without code, also needs the claim-ledger validator to pass and a named editor's approval of the changed claims before the merge. One exception, unless the project's AGENTS.md says otherwise: a pure data change (ledger rows or a corrected figure, no code) may skip the Codex review, provided the claim-ledger validator passes and a named editor approves it; record in the PR the commit SHA the editor approved and merge with that SHA. Otherwise the high-risk list wins over every exemption below.
6. **Update the docs:** after deploying, check the project's docs (developer guide, runbooks, test inventories, READMEs) against what is now live, and fix anything stale — including older passages the change made wrong, not only the section for the new feature. Docs-only follow-ups go out as their own PR without a Codex pass. Say in the final message which docs were updated, or that none needed it.

Report the review rounds in the PR description and the final message.

# Reverting

When a merged change goes wrong:

- **Code:** revert the PR through a PR: `gh pr revert <number>` (or GitHub's Revert button), let the required checks pass, then merge it with `--match-head-commit`. A clean, unedited revert of an already-reviewed merge needs no Codex review; a revert with conflicts or edits is a new change and gets the normal loop. Never use `--admin` or disable protection to get a revert in.
- **Deploy:** if production is broken now, roll back on the hosting platform first (the project's AGENTS.md should name the command), then merge the revert so the code matches what's live. Tell the user before rolling back.
- **Can't be undone by git:** database migrations (run the migration's written rollback step), sent emails/posts (send a correction), and published facts (revert the ledger change and flag it to the editor as a correction). Ask the user before any of these.
- **After:** fix forward on a new branch with a test that would have caught it, through the normal loop.

# Codex Code Review

Claude is the main coding agent; Codex is the second-opinion reviewer. In any git repository:

- **When:** for every change that will become a PR or a direct push to a default branch, after tests pass and before opening the PR or pushing, and again after fixing its findings (see Delivery Workflow). You may skip it for docs-only and automated commits and for one-line fixes, but never when the change touches anything on the high-risk list (pure data changes are handled as described there). A change that edits calculation, export or publishing code always gets the Codex review, plus the editor approval above if it changes published claims.
- **How:** always use the `review` profile (`-p review`, i.e. `~/.codex/review.config.toml`: high effort, default service tier); keep the base `~/.codex/config.toml` (often maximum effort and a priority tier) for your own interactive Codex sessions. Run in the background; it takes a few minutes. The `< /dev/null` stops it waiting on stdin.
  - **First round:** `codex -p review review --base <base-branch> < /dev/null`, on committed work. `--uncommitted` is fine for early feedback, but it has no SHA, so it can't be the review a merge relies on.
  - **Re-reviews:** when the only change since the last review is one fix commit, review just that commit: `codex -p review review --commit <sha> < /dev/null`. After a rebase, a merge from base, conflict resolution or several new commits, review the whole branch again with `--base`, because a single-commit review can miss how the pieces interact.
  - **Focused pass:** the CLI rejects custom instructions combined with `--base`/`--uncommitted`/`--commit`; when a change has a known risk area, run `codex -p review exec -s read-only "Review git diff <base-branch>...HEAD for <risk, e.g. paywall bypasses and tracking>. Tests already pass; don't run them. Report findings with file:line; change nothing." < /dev/null`.
- **Usage:** Codex runs on the user's limited ChatGPT plan. As a rough guide from one heavy user's runs (yours will differ), a full-branch review at maximum effort and priority tier can cost 1.4M–1.9M tokens for a ~300-line diff; a delta review with the profile costs ~325k. Don't trigger Codex cloud's automatic PR review (no "@codex review" comments); the local CLI review is the one that counts. If Codex reports a usage limit, say so and continue under "If it can't run".
- **Keep it current:** if Codex errors that the model "requires a newer version of Codex", update it (`npm install -g @openai/codex@latest`) and re-run.
- **Then:** read every finding. Fix the real ones and re-run tests; for any you disagree with, keep the code and give the reason. Don't silently ignore a finding, and don't apply one you believe is wrong just because Codex raised it.
- **Report:** in the PR description and the final message, summarize what Codex flagged and what was done about each item (fixed / declined and why).
- **If it can't run** (`codex` not installed, not signed in, no git repo, or it errors or hangs past ~10 minutes): say so plainly. Local work and opening the PR can continue, but don't merge without the user's explicit go-ahead, and never claim a review that didn't happen.
- Codex reviews code only. Live configuration changes (admin settings, dashboards, DNS, CMS settings) still need the user's own check.

# Fact-checking and published claims

When a project publishes factual claims (stories, charts, dashboards, timelines, records data):

- Use the `verifying-investigative-claims` skill. Every published number, quote and characterization needs a claim-ledger row with an exact source locator.
- Never present sample, fixture or demo data as live. Anything not from a real source carries a visible SAMPLE label.
- Fail closed: if a source, locator, calculation or human approval is missing, the claim stays `draft` or `blocked` and the last verified output stays up.
- Only a named human approves a claim for publication. Passing tests, a Codex review or a deadline is not approval.
- Don't paste confidential source material, unpublished drafts or personal data into third-party services (including Codex review packets) without the editor's authorization.
