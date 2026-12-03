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
2. **Codex review:** run the Codex review below and read every finding.
3. **Fix:** Claude fixes the real findings and re-runs tests; findings it disagrees with are declined with a reason.
4. **Codex re-review:** run Codex again on just the fix commit (delta review, see below). Repeat steps 3–4 until Codex reports no actionable findings (or only ones Claude has declined with a reason). There is no round limit: keep going while each round finds real problems. Stop and ask the user only if the loop is going in circles: Codex re-raises a finding Claude already declined with a reason, or a fix for one finding reintroduces an earlier one.
5. **Deploy:** once Codex is clean, open the PR, merge and deploy through the project's own release process, then verify it live. The project's approval rules (e.g. a repo's AGENTS.md high-risk list) still apply: ask before merging where they require it.
   - **Exact commit:** put the commit SHA Codex last reviewed in the PR description, and merge with `--match-head-commit <that SHA>`. If the head changes after review (a fix, rebase or merge from base), run Codex again on the new head first.
   - **Never bypass protection:** don't use admin overrides, `--admin`, or disable branch protection to merge. If a required check is pending, failing or missing, stop and report it.
   - **Default high-risk list** (applies when the repo doesn't define its own; a repo's list adds to it): auth and permissions, payments, paywalls and subscriptions, secrets, CI workflows and branch protection, database migrations, infrastructure and DNS, destructive or hard-to-reverse data operations, and live email sends. For these, prepare the PR with tests and the Codex review, then ask before merging.
6. **Update the docs:** after deploying, check the project's docs (developer guide, runbooks, test inventories, READMEs) against what is now live, and fix anything stale — including older passages the change made wrong, not only the section for the new feature. Docs-only follow-ups go out as their own PR without a Codex pass. Say in the final message which docs were updated, or that none needed it.

Report the review rounds in the PR description and the final message.

# Codex Code Review

Claude is the main coding agent; Codex is the second-opinion reviewer. In any git repository:

- **When:** for every change that will become a PR or a direct push to a default branch, after tests pass and before opening the PR or pushing, and again after fixing its findings (see Delivery Workflow). Skip it for docs-only, data-only or automated commits, and for one-line fixes unless they touch auth, payments, paywalls, secrets or public endpoints.
- **How:** always use the `review` profile (`-p review`, i.e. `~/.codex/review.config.toml`: high effort, default service tier); keep the base `~/.codex/config.toml` (often maximum effort and a priority tier) for your own interactive Codex sessions. Run in the background; it takes a few minutes. The `< /dev/null` stops it waiting on stdin.
  - **First round:** `codex -p review review --base <base-branch> < /dev/null` (or `--uncommitted` if the work isn't committed yet).
  - **Re-reviews and new heads** (fix commits, merges from base): review only the new commit, `codex -p review review --commit <sha> < /dev/null`. Don't re-review the whole branch.
  - **Focused pass:** the CLI rejects custom instructions combined with `--base`/`--uncommitted`/`--commit`; when a change has a known risk area, run `codex -p review exec "Review git diff <base-branch>...HEAD for <risk, e.g. paywall bypasses and tracking>. Tests already pass; don't run them. Report findings with file:line; change nothing." < /dev/null`.
- **Usage:** Codex runs on the user's limited ChatGPT plan. As a rough guide, a full-branch review at maximum effort and priority tier can cost 1.4M–1.9M tokens for a ~300-line diff; a delta review with the profile costs ~325k. Don't trigger Codex cloud's automatic PR review (no "@codex review" comments); the local CLI review is the one that counts. If Codex reports a usage limit, say so and continue under "If it can't run".
- **Keep it current:** if Codex errors that the model "requires a newer version of Codex", update it (`npm install -g @openai/codex@latest`) and re-run.
- **Then:** read every finding. Fix the real ones and re-run tests; for any you disagree with, keep the code and give the reason. Don't silently ignore a finding, and don't apply one you believe is wrong just because Codex raised it.
- **Report:** in the PR description and the final message, summarize what Codex flagged and what was done about each item (fixed / declined and why).
- **If it can't run** (`codex` not installed, not signed in, no git repo, or it errors or hangs past ~10 minutes): say so plainly and continue; never claim a review that didn't happen.
- Codex reviews code only. Live configuration changes (admin settings, dashboards, DNS, CMS settings) still need the user's own check.

# Fact-checking and published claims

When a project publishes factual claims (stories, charts, dashboards, timelines, records data):

- Use the `verifying-investigative-claims` skill. Every published number, quote and characterization needs a claim-ledger row with an exact source locator.
- Never present sample, fixture or demo data as live. Anything not from a real source carries a visible SAMPLE label.
- Fail closed: if a source, locator, calculation or human approval is missing, the claim stays `draft` or `blocked` and the last verified output stays up.
- Only a named human approves a claim for publication. Passing tests, a Codex review or a deadline is not approval.
- Don't paste confidential source material, unpublished drafts or personal data into third-party services (including Codex review packets) without the editor's authorization.
