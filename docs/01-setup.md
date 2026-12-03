# 1. Setup

You can let Claude Code do most of this with [Prompt 1 in `PROMPT.md`](../PROMPT.md). This page is the manual version, and the reference for the steps only you can do.

## Tools

| Tool | Install | Sign in |
| --- | --- | --- |
| Claude Code | Desktop app (Code tab), or `npm install -g @anthropic-ai/claude-code` | First run of `claude` |
| Codex CLI | `npm install -g @openai/codex` | `codex login` (uses your ChatGPT plan) |
| GitHub CLI | `brew install gh` (macOS) or see cli.github.com | `gh auth login` |
| Python 3.9+ | Usually preinstalled on macOS/Linux | n/a |

Check:

```bash
claude --version && codex --version && gh auth status && python3 --version
```

Keep Codex current. If a review fails with a message that the model "requires a newer version of Codex":

```bash
npm install -g @openai/codex@latest
```

## Global instructions and config

| File | From this repo | What it does |
| --- | --- | --- |
| `~/.claude/CLAUDE.md` | [`templates/CLAUDE.md`](../templates/CLAUDE.md) | Tells every Claude Code session to run the plan → Codex review → CI → deploy loop, and the fact-checking rules |
| `~/.codex/review.config.toml` | [`templates/codex-review.config.toml`](../templates/codex-review.config.toml) | A cheaper "review" profile Claude uses when it calls Codex (`codex -p review …`) |
| `~/.claude/settings.json` | [`templates/claude-settings.json`](../templates/claude-settings.json) | Model `opusplan` (Opus plans, Sonnet executes), medium effort, plugin marketplaces |

If you already have a `~/.claude/CLAUDE.md`, merge rather than replace: the file is just Markdown, and Claude follows all of it.

## Model and effort

- **`opusplan`**: Opus does the thinking in plan mode, then Sonnet does the edits. Good balance of quality and cost for daily work. Switch to plain Opus for hard debugging or architecture.
- **Effort `medium`** as the default. Raise it for a gnarly bug; you don't need maximum effort to rename a column.
- Use **plan mode** (Shift+Tab in the terminal, or the mode picker in the app) for anything multi-file or ambiguous. Approve the plan before Claude edits.

## Plugins

Plugin installs need your approval, so run these yourself inside Claude Code:

```text
/plugin install superpowers@claude-plugins-official
/plugin marketplace add jamditis/claude-skills-journalism
/plugin install journalism-core@claude-skills-journalism
```

Optional but useful:

```text
/plugin install frontend-design@claude-plugins-official
/plugin install code-review@claude-plugins-official
```

Run `/plugin` with no arguments to browse and manage what's installed. What each one is for is in [`03-plugins-and-skills.md`](03-plugins-and-skills.md).

Codex can use the same journalism plugin: add the `https://github.com/jamditis/claude-skills-journalism.git` marketplace in Codex's plugin settings and enable `journalism-core`.

## The verification skill

Copy [`skills/verifying-investigative-claims`](../skills/verifying-investigative-claims) into both skill folders so Claude Code and Codex share it:

```bash
cp -R skills/verifying-investigative-claims ~/.claude/skills/
```

```bash
cp -R skills/verifying-investigative-claims ~/.codex/skills/
```

Then run its tests:

```bash
python3 ~/.claude/skills/verifying-investigative-claims/scripts/test_validate_claim_ledger.py
```

## Permissions

Claude Code asks before running commands it hasn't been allowed. Don't start by turning prompts off. Work normally for a week, then run `/fewer-permission-prompts`: it reads your history and proposes an allowlist of the read-only commands you keep approving. Keep pushes, merges, deploys and anything destructive behind a prompt.
