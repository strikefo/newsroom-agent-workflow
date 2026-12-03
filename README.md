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
     Codex re-reviews ONLY the     PR (reviewed SHA in body)
     fix commit (delta review)           │
                │                        ▼
                └──────► loop      CI "Verify" must pass
                                         │
                                         ▼
                      merge --match-head-commit <reviewed SHA>
                                         │
                                         ▼
                      deploy ─► verify live ─► update docs
```

Two different model families review each other's blind spots. CI checks that the tests actually pass on a clean machine. `--match-head-commit` makes sure what merges is exactly what Codex reviewed. And for journalism work, a **claim ledger** keeps every published number traceable to a source coordinate that a human editor has signed off on.

## Start here

| If you want to… | Read |
| --- | --- |
| Set everything up by pasting one prompt into Claude Code | [`PROMPT.md`](PROMPT.md) |
| Install the tools by hand | [`docs/01-setup.md`](docs/01-setup.md) |
| Understand the review loop and why it's shaped this way | [`docs/02-the-loop.md`](docs/02-the-loop.md) |
| Know which plugins and skills (Superpowers etc.) to use and when | [`docs/03-plugins-and-skills.md`](docs/03-plugins-and-skills.md) |
| Add CI and branch protection to a repo | [`docs/04-ci-and-branch-protection.md`](docs/04-ci-and-branch-protection.md) |
| Apply fact-checking and verification rules to code | [`docs/05-journalism-verification.md`](docs/05-journalism-verification.md) |
| Write good day-to-day prompts | [`docs/06-daily-prompts.md`](docs/06-daily-prompts.md) |

## What's in the repo

```
PROMPT.md                         one-shot bootstrap prompt for Claude Code
docs/                             the guide
templates/
  CLAUDE.md                       global instructions (~/.claude/CLAUDE.md)
  AGENTS.md                       per-project instructions for a newsroom repo
  codex-review.config.toml        Codex "review" profile (~/.codex/review.config.toml)
  claude-settings.json            suggested ~/.claude/settings.json
  github/workflows/verify.yml     minimal CI gate
  github/pull_request_template.md PR body with review rounds + reviewed SHA
examples/                         worked claim + source ledgers (fictional data)
skills/
  verifying-investigative-claims/ skill + claim/source ledgers + validator (works in Claude Code and Codex)
```

## Prerequisites

- A Claude subscription (Pro or Max) or API access, for Claude Code
- A ChatGPT plan that includes Codex, for the Codex CLI
- A GitHub account and the `gh` CLI
- Git, Node.js 18+ (for the Codex CLI), and Python 3.9+ (for the ledger validator)

## A note on cost

Codex reviews are not free: on a typical plan, a full-branch review of a ~300-line diff at maximum effort can burn well over a million tokens. The setup here uses a cheaper **review profile** (high effort, default tier) and reviews only the *new commit* on re-review rounds, which brings a re-review down to a few hundred thousand tokens while still catching real bugs. See [`docs/02-the-loop.md`](docs/02-the-loop.md#cost-control).

## License

MIT. See [`LICENSE`](LICENSE). The `verifying-investigative-claims` skill is included under the same license. Third-party plugins mentioned here (Superpowers, journalism-core and others) have their own licenses and are installed from their own repositories.
