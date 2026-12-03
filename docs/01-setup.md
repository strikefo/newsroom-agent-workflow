# 1. Setup

You can let Claude Code do most of this with [Prompt 1 in `PROMPT.md`](../PROMPT.md). This page is the manual version, and the reference for the steps only you can do.

## Get the guide

Clone it somewhere of its own, not inside one of your projects, and work from its folder for the copy commands below:

```bash
git clone https://github.com/strikefo/newsroom-agent-workflow.git ~/newsroom-agent-workflow
```

```bash
cd ~/newsroom-agent-workflow
```

## Tools

| Tool | Install | Sign in |
| --- | --- | --- |
| Claude Code | The Claude desktop app (Code tab), and/or the terminal CLI: Anthropic's native installer (see Anthropic's Claude Code setup docs) or `npm install -g @anthropic-ai/claude-code` (needs Node 22+) | Desktop: your Claude account. Terminal: the first run of `claude` |
| Codex CLI | `npm install -g @openai/codex` | `codex login` (the guide assumes ChatGPT sign-in; an API key is billed per token) |
| GitHub CLI | `brew install gh` on macOS, or see cli.github.com | `gh auth login` |
| Python 3.9+ | Usually preinstalled on macOS and Linux | n/a |

The npm installs need Node.js and npm (Node 22 or newer covers both CLIs). For Claude Code, the native installer is the simpler route; if `claude --version` doesn't work after an npm install, use it instead. If you only use the desktop app you can skip the `claude` CLI, but you still need the Codex CLI, because Claude runs `codex` as a command to get its review.

Check each tool on its own, so one missing tool doesn't hide the rest:

```bash
codex --version
```

```bash
codex login status
```

```bash
gh auth status
```

```bash
python3 --version
```

```bash
claude --version
```

(The last one only matters if you use the terminal CLI.)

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

If you already have any of these, merge rather than replace. `CLAUDE.md` is plain Markdown and Claude follows all of it; the settings file is JSON, so add keys rather than overwriting.

## Model and effort

- **`opusplan`**: Opus does the thinking in plan mode, then Sonnet does the edits. A good balance of quality and cost for daily work. Switch to Opus with `/model` for hard debugging or architecture.
- **Effort `medium`** as the default. Raise it for a gnarly bug.
- Use **plan mode** (Shift+Tab in the terminal, or the mode picker in the desktop app) for anything multi-file or ambiguous. Approve the plan before Claude edits.

## Plugins

Plugin installs need your approval. Check with your newsroom before installing third-party plugins on a work machine.

**In Claude Code** (type these in the message box, desktop or terminal):

```text
/plugin install superpowers@claude-plugins-official
```

```text
/plugin marketplace add jamditis/claude-skills-journalism
```

```text
/plugin install journalism-core@claude-skills-journalism
```

Optional:

```text
/plugin install frontend-design@claude-plugins-official
```

Run `/plugin` on its own to browse and manage what's installed.

**In Codex** (type these in your terminal):

```bash
codex plugin marketplace add jamditis/claude-skills-journalism
```

```bash
codex plugin add journalism-core@claude-skills-journalism
```

What each plugin is for is in [`03-plugins-and-skills.md`](03-plugins-and-skills.md).

## The verification skill

From the guide's folder, copy [`skills/verifying-investigative-claims`](../skills/verifying-investigative-claims) into both skill folders so Claude Code and Codex share it:

```bash
mkdir -p ~/.claude/skills ~/.codex/skills
```

```bash
cp -R skills/verifying-investigative-claims ~/.claude/skills/
```

```bash
cp -R skills/verifying-investigative-claims ~/.codex/skills/
```

You should now have `~/.claude/skills/verifying-investigative-claims/SKILL.md`. Run its tests:

```bash
python3 ~/.claude/skills/verifying-investigative-claims/scripts/test_validate_claim_ledger.py
```

## Permissions

What Claude Code asks before doing depends on the permission mode you pick and the allow rules in your settings. Start with the default mode and approve as you go. After a week, `/fewer-permission-prompts` can read your history and propose allow rules for the read-only commands you keep approving; it writes them to the project's `.claude/settings.json`, so read what it proposes before accepting. Keep pushes, merges, deploys and anything destructive behind a prompt.

A high-risk list in `CLAUDE.md` is an instruction Claude follows, not a lock. The hard stops are on GitHub: branch protection and required checks (see [`04-ci-and-branch-protection.md`](04-ci-and-branch-protection.md)).
