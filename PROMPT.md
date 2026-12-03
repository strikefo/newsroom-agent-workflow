# The bootstrap prompt

Open Claude Code in any folder (a terminal `claude`, or the desktop app's Code tab) and paste the prompt below. It sets up your machine once. Then use the second prompt inside each project you want to bring into the workflow.

It is written to **ask before it overwrites anything** and to stop and tell you what to do for steps only you can do (signing in, approving plugin installs).

---

## Prompt 1: set up my machine (run once)

```text
I want to replicate the "Claude Code + Codex review + CI" workflow from
https://github.com/strikefo/newsroom-agent-workflow on this machine. Clone or
read that repo first, then do the following. Ask me before overwriting any
existing file; when a file already exists, show me a merged version instead
of replacing it.

1. Check what's installed and report versions: git, gh (and whether
   `gh auth status` is signed in), node, python3, claude, codex.
   - If the Codex CLI is missing, tell me the install command
     (`npm install -g @openai/codex`) and wait for me to run it and sign in
     with `codex login`.
   - If gh isn't signed in, tell me to run `gh auth login`.

2. Global Claude Code instructions: install templates/CLAUDE.md as
   ~/.claude/CLAUDE.md. If I already have one, merge: keep my existing
   rules, add the "Working Efficiently", "Delivery Workflow" and
   "Codex Code Review" sections, and show me the diff before writing.

3. Codex review profile: install templates/codex-review.config.toml as
   ~/.codex/review.config.toml. If I already have
   ~/.codex/config.toml, leave it alone: the profile only layers on top.

4. Claude Code settings: compare templates/claude-settings.json with my
   ~/.claude/settings.json and propose only the additions (model
   "opusplan", effortLevel "medium"). Don't remove anything I have.

5. Skills: copy skills/verifying-investigative-claims into both
   ~/.claude/skills/ and ~/.codex/skills/, then run its tests:
   `python3 ~/.claude/skills/verifying-investigative-claims/scripts/test_validate_claim_ledger.py`.

6. Plugins: I need Superpowers (claude-plugins-official) and
   journalism-core (from github.com/jamditis/claude-skills-journalism).
   You can't approve plugin installs for me, so print the exact commands
   for me to run (see docs/01-setup.md), then wait for me to say they're done
   and confirm the skills show up.

7. Finish with a short checklist of what's installed, what I still need to
   do myself, and a one-paragraph summary of how the loop works.
```

---

## Prompt 2: bring a project into the workflow (run in each repo)

Run this from inside the project's folder.

```text
Bring this repository into the Claude Code + Codex review + CI workflow from
https://github.com/strikefo/newsroom-agent-workflow. Read docs/04 and docs/05
in that repo first. Work on a new branch, and don't push or merge anything
until I say so.

1. Read the README and any existing CLAUDE.md / AGENTS.md. Work out how this
   project runs its tests, builds, and deploys. Ask me about anything you
   can't find.

2. Write an AGENTS.md for this repo from templates/AGENTS.md: fill in what
   the project is, the real test/build/deploy commands, where secrets live
   (never the secrets themselves), and the ground rules. If the project
   publishes factual claims (stories, charts, dashboards, timelines,
   records data), keep the "Verification rules" section and adapt it; if
   it doesn't, remove that section. Add a one-line CLAUDE.md containing
   `@AGENTS.md` so Claude Code and Codex read the same file.

3. CI: add .github/workflows/verify.yml adapted from
   templates/github/workflows/verify.yml so it runs this project's real
   tests with no network, secrets or live config. Add
   .github/pull_request_template.md from the template.

4. Run the tests locally and make sure they pass. If there are no tests,
   say so and propose the smallest useful set (start with whatever
   calculates or transforms data that ends up published).

5. Commit, then run the Codex review on the branch as described in my
   global CLAUDE.md, fix real findings, and re-review until clean.

6. Tell me the exact `gh` commands to (a) open the PR and (b) turn on
   branch protection for main requiring the "Verify" check, and wait for
   me to approve before running them. Changing branch protection is a
   high-risk action.
```

---

## Prompt 3: what a normal request looks like afterwards

Once both are set up you don't need to repeat the workflow in every request: the global `CLAUDE.md` tells Claude Code to run it. A normal request is just the task plus anything unusual:

```text
Add a "last verified" date to each timeline entry, sourced from the
claim ledger's reviewed_at column. Entries with no approved claim should
show "unverified" and be excluded from the public export. Ship it.
```

More examples are in [`docs/06-daily-prompts.md`](docs/06-daily-prompts.md).
