# 3. Plugins and skills

Skills are packaged instructions Claude loads when a task matches. Plugins bundle skills, slash commands and hooks. You mostly don't call them by hand: once installed, Claude picks the right one. Knowing what they do helps you ask for the right thing.

## Superpowers (obra/superpowers)

A set of process skills that make Claude work like a disciplined engineer instead of jumping straight to code. Installed from `claude-plugins-official`.

| Skill | When it kicks in | Why it matters for newsroom code |
| --- | --- | --- |
| `brainstorming` | Before building anything new | Pins down what the tool is actually for before code exists. Good for "build a FOIA tracker" requests that hide ten decisions. |
| `writing-plans` / `executing-plans` | Multi-step work with a spec | Turns the brainstorm into a checklist you can approve, then works through it. |
| `test-driven-development` | Any feature or bug fix | Write the failing test first. For data code, the test *is* the fact check of the calculation. |
| `systematic-debugging` | Any bug or unexpected output | Find the root cause before changing code. Stops "fixes" that just hide a bad number. |
| `verification-before-completion` | Before claiming something is done | Run the thing and show the output. No "should work now". |
| `requesting-code-review` / `receiving-code-review` | Around the Codex loop | How to ask for and weigh review findings, including pushing back on wrong ones. |
| `using-git-worktrees` | Parallel or risky work | Each task on its own branch in its own folder; main stays clean. |
| `finishing-a-development-branch` | Wrapping up | Merge, PR or clean up, with the tests re-run first. |
| `dispatching-parallel-agents` / `subagent-driven-development` | Large independent pieces | Hands separate parts to subagents. Costs more; use it when parts really are independent. |

Your own `CLAUDE.md` overrides Superpowers where they conflict. For example, Superpowers wants a brainstorm before everything, while the template's "small, clear tasks: implement directly" rule lets a one-line fix skip it.

## journalism-core (jamditis/claude-skills-journalism)

Sixteen newsroom skills. The ones that matter most when building tools:

- `fact-check-workflow` and `source-verification`: claim-by-claim checking and source assessment.
- `data-journalism`: methodology, denominators, comparisons; pairs with the claim ledger.
- `foia-requests`: drafting and tracking records requests (the `missing` source status in the ledger is where outstanding requests live).
- `social-media-intelligence` and `photo-metadata`: OSINT and image verification.
- `newsroom-style` and `ai-writing-detox`: AP-style copy and stripping AI tells from anything readers see (UI text, alerts, newsletters).
- `editorial-workflow`, `interview-prep`, `interview-transcription`, `story-pitch`, `newsletter-publishing`: useful when the tool supports the reporting process itself.

## verifying-investigative-claims (this repo)

The skill in [`skills/`](../skills/verifying-investigative-claims). It gives Claude and Codex the same evidence contract: source ledger, claim ledger, issues log, and a validator that fails when a "publishable" claim lacks a verified source copy or a named human approval. Details in [`05-journalism-verification.md`](05-journalism-verification.md).

## Built-in commands worth knowing

| Command | Use |
| --- | --- |
| `/init` | Writes a first `CLAUDE.md` for a repo from its code. Then replace it with the `AGENTS.md` pattern from this repo. |
| `/code-review` | Claude's own bug-focused review of the diff. A useful extra pass on high-risk changes; doesn't replace Codex. |
| `/simplify` | Cleanup pass for reuse and simplicity, not bugs. |
| `/security-review` | Security pass on the pending changes. Run it on anything touching auth, uploads, subscriber data or public endpoints. |
| `/fewer-permission-prompts` | After a week of use, proposes an allowlist of safe read-only commands you keep approving. |
| `/ship` | Commit, push, open the PR, review it, and watch it until merged or closed. Claude won't merge it for you. |
| `/steward` | Watch an open PR and handle CI failures, conflicts and review comments. |
| `/plugin` | Browse, install and manage plugins. |
| `/model` | Switch model mid-session for a hard problem. |

## Other plugins worth a look

- `frontend-design`: stops dashboards and interactives from looking like a generic template.
- `code-review` (official): a structured review plugin if you want a second Claude-side pass.
- `humanizer`: rewrites text to remove AI patterns, for reader-facing copy.

## Memory and project instructions

- `~/.claude/CLAUDE.md`: how you work, everywhere (the loop).
- `<repo>/AGENTS.md` + a one-line `CLAUDE.md` containing `@AGENTS.md`: what's true about *this* project. Codex reads `AGENTS.md` and Claude Code reads `CLAUDE.md`, so this way both get the same file.
- Keep a **Status** section in `AGENTS.md` that records what has been verified against real sources and the gotchas you found. It's the single most useful thing for the next session, human or agent.
