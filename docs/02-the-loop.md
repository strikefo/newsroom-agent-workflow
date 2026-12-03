# 2. The loop

The whole workflow lives in `~/.claude/CLAUDE.md`, so you don't have to ask for it each time. You ask for the change; Claude runs the loop and reports the review rounds at the end.

## Steps

1. **Plan and implement.** Claude plans in proportion to the task (plan mode for anything multi-file or ambiguous, straight to code for small, clear fixes), writes the change, and gets the tests passing.
2. **Codex review.** Claude runs Codex in the background with the review profile:
   ```bash
   codex -p review review --base main < /dev/null
   ```
   `--uncommitted` reviews work that isn't committed yet. `< /dev/null` stops Codex waiting for input.
3. **Fix or decline.** Claude reads every finding. Real ones get fixed and the tests re-run. Ones it disagrees with are declined *with a reason*, written down. It never silently ignores a finding and never applies one it thinks is wrong just because Codex said so.
4. **Delta re-review.** Codex reviews only the fix commit:
   ```bash
   codex -p review review --commit <fix-sha> < /dev/null
   ```
   Repeat 3–4 until Codex has nothing actionable left. No round limit while rounds keep finding real problems. Claude stops and asks you only if the loop goes in circles: Codex re-raises something already declined, or a fix reintroduces an earlier finding.
5. **Ship.** Open the PR with the last-reviewed SHA in the body, wait for CI, then
   ```bash
   gh pr merge <n> --squash --match-head-commit <reviewed-sha>
   ```
   If the head moved after review (a rebase, a merge from main, one more fix), Codex reviews the new head first. Never `--admin`, never turn off protection to get a merge through. High-risk changes stop here for your approval.
6. **Verify live and update docs.** After deploy, check the real thing (the page, the endpoint, the dashboard), then fix any docs the change made stale, including older passages, not just the new section.

## Why two models

Claude wrote the code, so it shares its own blind spots. Codex is a different model family that reads the diff cold. In practice it catches things like off-by-one date boundaries, a filter applied after an aggregate instead of before, missing escaping in a template, or a cache key that ignores a parameter. Codex is the reviewer, not the author: it never edits, and Claude stays responsible for deciding what's real.

## Focused passes

When a change has a specific risk, ask for a focused pass instead (the CLI won't combine custom instructions with `--base`/`--commit`):

```bash
codex -p review exec "Review git diff main...HEAD for ways an unverified or draft claim could reach the public export. Tests already pass; don't run them. Report findings with file:line; change nothing." < /dev/null
```

Good focus areas for newsrooms: embargo leaks, draft content reaching public builds, PII in logs or fixtures, timezone/date-boundary errors in counts, rounding that changes a headline number, and paywall or subscriber-list handling.

## Cost control

Codex runs on your ChatGPT plan's limits.

| Review | Rough cost (~300-line diff) |
| --- | --- |
| Full branch, maximum effort, priority tier | 1.4M–1.9M tokens |
| Delta (`--commit`), review profile (high effort, default tier) | ~325k tokens |

So: use the review profile, re-review only the new commit, skip review for docs-only and data-only commits, and skip one-line fixes unless they touch auth, payments, paywalls, secrets or public endpoints. Don't trigger Codex cloud's automatic PR review with `@codex review` comments on top; the local review already covered it.

If Codex can't run (not installed, signed out, out of quota, or hangs past ~10 minutes), Claude says so plainly and carries on. It must never claim a review that didn't happen.

## Running it the other way round

The roles can swap: if you prefer driving from Codex, put the same loop in `~/.codex/AGENTS.md` with Claude Code as the reviewer (`claude -p "Review git diff main...HEAD …"`). Keep one rule either way: what goes into a review is a diff of *code*. Strip credentials, private records and unpublished reporting from anything sent to the other model.

## What the PR description looks like

See [`templates/github/pull_request_template.md`](../templates/github/pull_request_template.md): what and why, risk, tests, a table of review rounds with what was fixed or declined, the reviewed SHA, the verification status for journalism projects, and the live check.
