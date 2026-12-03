# Newsroom Agent Workflow

A working setup for building journalism software with **Claude Code** as the main coding agent and **OpenAI Codex** as an independent second-opinion reviewer, with CI and branch protection as the final gate and a fact-checking discipline built in for anything that publishes claims.

It's written for reporters, editors and newsroom developers who build data tools, dashboards, timelines, records trackers and publishing automation, where a wrong number is a correction rather than a bug ticket.

## The loop in one picture

```
 you ──► Claude Code: plan ─► implement ─► tests pass
                                   │
                                   ▼
                  Codex review (independent model, read-only)
                                   │
                ┌──── real findings? ────┐
               yes                       no
                │                        │
     Claude fixes, re-tests,             ▼
     Codex re-reviews the fix      PR (reviewed SHA in body)
     (or the whole branch again          │
     after a rebase)                     │
                │                        ▼
                └──────► loop      CI check "verify" must pass
                                         │
                                         ▼
                      merge --match-head-commit <reviewed SHA>
                                         │
                                         ▼
                      deploy ─► verify live ─► update docs
```

A second model family reads the diff cold and catches blind spots the author shares with itself. CI checks that the tests actually pass on a clean machine, and branch protection makes that check required. `--match-head-commit` refuses the merge if the pull request changed after the SHA you reviewed. And for journalism work, a **claim ledger** keeps every published number traceable to a source location that a named editor has signed off on.

What's enforced and what isn't: GitHub enforces the CI check. The Codex review is a practice Claude follows because your instructions tell it to; nothing on GitHub verifies it happened. The PR description's review table is the record.

## Words you'll see

| Term | Meaning here |
| --- | --- |
| **PR** (pull request) | A proposed change on its own branch, shown on GitHub for review before it joins `main` |
| **CI** | GitHub Actions running the tests on a fresh machine for every PR |
| **Branch protection** | A GitHub rule that blocks merging into `main` until required checks pass |
| **Commit SHA** / **head** | A commit's 40-character ID; the *head* is the latest commit on the PR's branch |
| **Base** | The branch the PR merges into, usually `main` |
| **Delta review** | Codex reviewing only one new commit instead of the whole branch |
| **Fixture** | A saved copy of a real API response or file that tests run against, so tests need no live access |
| **SHA-256** (in the ledger) | A fingerprint of a source file's exact bytes. Same name family as a commit SHA, different job: it proves the PDF you cite is the one you kept |
| **Source locator** | The exact spot in a source: PDF page and table row, spreadsheet cell, recording timestamp |
| **Skill / plugin** | Packaged instructions (and sometimes commands) that Claude Code or Codex load for a kind of task |

## Start here

| If you want to… | Read |
| --- | --- |
| Set everything up by pasting prompts into Claude Code: Prompt 1 once per machine, then Prompt 2 once per project | [`PROMPT.md`](PROMPT.md) |
| Install the tools by hand | [`docs/01-setup.md`](docs/01-setup.md) |
| Understand the review loop and why it's shaped this way | [`docs/02-the-loop.md`](docs/02-the-loop.md) |
| Know which plugins and skills (Superpowers etc.) to use and when | [`docs/03-plugins-and-skills.md`](docs/03-plugins-and-skills.md) |
| Add CI and branch protection to a repo | [`docs/04-ci-and-branch-protection.md`](docs/04-ci-and-branch-protection.md) |
| Apply fact-checking and verification rules to code | [`docs/05-journalism-verification.md`](docs/05-journalism-verification.md) |
| Write good day-to-day prompts | [`docs/06-daily-prompts.md`](docs/06-daily-prompts.md) |

## What's in the repo

```
PROMPT.md                         bootstrap prompts: once per machine, once per project
docs/                             the guide
templates/
  CLAUDE.md                       global instructions (~/.claude/CLAUDE.md)
  AGENTS.md                       per-project instructions for a newsroom repo
  codex-review.config.toml        Codex "review" profile (~/.codex/review.config.toml)
  claude-settings.json            suggested ~/.claude/settings.json
  github/workflows/verify.yml     minimal CI gate
  github/pull_request_template.md PR body with review rounds + reviewed SHA
examples/                         worked claim, source and issue ledgers (fictional data)
skills/
  verifying-investigative-claims/ skill + claim/source ledgers + validator (works in Claude Code and Codex)
```

## Prerequisites

- A Claude subscription (Pro or Max) or API access, for Claude Code (the desktop app or the terminal `claude` command)
- A ChatGPT plan that includes Codex, for the Codex CLI. The guide assumes you sign in with ChatGPT; an OpenAI API key also works but is billed per token
- A GitHub account, `git`, and the `gh` CLI
- Node.js and npm if you install the CLIs with npm. The Claude Code npm package needs Node 22 or newer; the desktop app or Anthropic's native installer needs no Node
- Python 3.9+ for the ledger validator

## A note on cost

Codex reviews count against your plan's limits. In one heavy user's runs, a full-branch review of a ~300-line diff at maximum effort and priority tier used 1.4M–1.9M tokens, while a single-commit re-review with the cheaper **review profile** (high effort, default tier) used about 325k and still found real bugs. Your numbers will differ; the point is to use the profile and keep re-reviews small when you can. See [`docs/02-the-loop.md`](docs/02-the-loop.md#cost-control).

## License

MIT. See [`LICENSE`](LICENSE). The `verifying-investigative-claims` skill is included under the same license. Third-party plugins mentioned here (Superpowers, journalism-core and others) have their own licenses and are installed from their own repositories.
