# 2. The loop

The whole workflow lives in `~/.claude/CLAUDE.md`, so you don't have to ask for it each time. You ask for the change; Claude runs the loop and reports the review rounds at the end.

## Steps

1. **Plan and implement.** On a new branch, Claude plans in proportion to the task (plan mode for anything multi-file or ambiguous, straight to code for small, clear fixes), writes the change, and gets the tests passing.
2. **Commit, then Codex review.** Claude commits the complete change, checks nothing is left uncommitted, notes the commit SHA (`git rev-parse HEAD`), and runs Codex in the background with the review profile against the branch the PR will merge into:
   ```bash
   codex -p review review --base main < /dev/null
   ```
   `< /dev/null` stops Codex waiting for input. The review profile makes the commands Codex runs read-only and turns off requests to escalate out of that sandbox (`approval_policy = "never"`), so it can't edit your files. Without the second setting, a base config that auto-approves requests can let a write through; we tested this. (Connected tools such as MCP servers aren't covered; turn off any that can write for reviews.) `--uncommitted` exists for early feedback on unfinished work, but it has no SHA, so it can't be the review a merge relies on.
3. **Fix or decline.** Claude reads every finding. Real ones get fixed and the tests re-run. Ones it disagrees with are declined *with a reason*, written down. It never silently ignores a finding and never applies one it thinks is wrong just because Codex said so.
4. **Re-review.** If the only change since the last review is one fix commit, Codex reviews just that commit (a *delta review*):
   ```bash
   codex -p review review --commit <fix-sha> < /dev/null
   ```
   After a rebase, a merge from `main`, conflict resolution or several new commits, Codex reviews the whole branch again with `--base`, because a one-commit review can miss how the pieces fit together. Repeat 3–4 until Codex has nothing actionable left. There's no round limit while rounds keep finding real problems. Claude stops and asks you only if the loop goes in circles: Codex re-raises something already declined, or a fix reintroduces an earlier finding.
5. **Ship.** Push, open the PR with the reviewed SHA in the description, wait for CI, then merge with the reviewed SHA (worked example below). High-risk changes stop here for your approval.
6. **Verify live and update docs.** After deploy, check the real thing (the page, the endpoint, the dashboard), then fix any docs the change made stale, including older passages, not just the new section.

## Worked example: from branch to merge

What Claude runs (you can run it by hand too). Replace `main` if your repo's default branch is different. Claude writes the PR body into the temporary file itself; the editor line is for when you're doing it by hand.

```bash
git status --short                        # start clean: should print nothing
git switch main && git pull               # start from the latest main
git switch -c add-last-verified           # new branch
# ...edit, test...
git add src/timeline.py tests/test_timeline.py   # stage the task's files by name
git diff --cached                         # check exactly what will be committed
git commit -m "Show last-verified date"
git status --short                        # clean again? if not, something's left out
git rev-parse HEAD                        # note this SHA, e.g. 4f2c9e1...
codex -p review review --base main < /dev/null
# ...fix findings, commit, re-review as above; note the final SHA...
git push -u origin add-last-verified
body=$(mktemp) && cp .github/pull_request_template.md "$body"
${EDITOR:-nano} "$body"                   # by hand: fill in review rounds, reviewed SHA, tests
cat "$body"                               # read it before it goes public
gh pr create --title "Show last-verified date" --body-file "$body"
gh pr checks <number> --required --watch  # waits for the required "verify" check
gh pr merge <number> --squash --match-head-commit <final-reviewed-sha>
```

Stage files by name rather than with `git add -A`, so notes, source documents or other stray files don't end up in the commit. The second `git status` catches the opposite mistake: a file the tests used that you forgot to commit. Because Codex can open any file in the folder, not just the diff, run reviews in a checkout that contains only material cleared for the reviewer.

`--match-head-commit` refuses the merge if the PR's latest commit isn't the SHA you give it, so nothing pushed after the review can slip in. It doesn't know anything about Codex: it only compares SHAs. With `--squash` GitHub creates a new commit on `main`; record that merge commit in the PR as well. Use whatever merge method your repo allows (`--merge`, `--squash` or `--rebase`).

## Why two models

Claude wrote the code, so it shares its own blind spots. Codex is a different model family that reads the diff cold. In practice it catches things like off-by-one date boundaries, a filter applied after an aggregate instead of before, missing escaping in a template, or a cache key that ignores a parameter. Codex is the reviewer, not the author: the review profile keeps its commands read-only, and Claude stays responsible for deciding what's real.

Be clear about what's enforced. GitHub enforces the CI check. The Codex review is a practice: Claude follows it because your instructions say so, and the PR's review table is the record. Nothing on GitHub checks that it happened.

## Focused passes

When a change has a specific risk, ask for a focused pass instead (the CLI won't combine custom instructions with `--base`/`--commit`). `-s read-only` stops Codex changing files:

```bash
codex -p review exec -s read-only "Review git diff main...HEAD for ways an unverified or draft claim could reach the public export. Tests already pass; don't run them. Report findings with file:line; change nothing." < /dev/null
```

Good focus areas for newsrooms: embargo leaks, draft content reaching public builds, personal data in logs or fixtures, time-zone and date-boundary errors in counts, rounding that changes a headline number, and paywall or subscriber-list handling.

## What gets sent to Codex

A review sends the diff, and whatever files Codex chooses to open in the repository, to OpenAI. For most newsroom code that's fine. If a repository holds confidential source material, unpublished drafts or personal data, keep those out of the repository (or out of the review) unless your newsroom has agreed what each AI provider may receive. The same goes for Claude.

## Cost control

Codex runs against your ChatGPT plan's limits. In one heavy user's runs on ~300-line diffs:

| Review | Tokens used |
| --- | --- |
| Full branch, maximum effort, priority tier | 1.4M–1.9M |
| Single commit, review profile (high effort, default tier) | ~325k |

Your numbers will differ. The habits that keep them down: use the review profile, do single-commit re-reviews when only one fix changed, skip review for docs-only changes, and don't also trigger Codex's cloud review with `@codex review` comments.

If Codex can't run (not installed, signed out, out of quota, or hung for 10+ minutes), Claude says so plainly. It can keep working and open the PR, but it won't merge without your explicit go-ahead, and it must never claim a review that didn't happen.

## Running it the other way round

The roles can swap: if you prefer driving from Codex, put the same loop in `~/.codex/AGENTS.md` with Claude Code as the reviewer (`claude -p "Review git diff main...HEAD …"`). Give the reviewer only what it needs, and check what's in the diff before you send it.

## What the PR description looks like

See [`templates/github/pull_request_template.md`](../templates/github/pull_request_template.md): what and why, risk, tests, a table of review rounds with what was fixed or declined, the reviewed SHA and merge commit, the verification status for journalism projects, and the live check.
