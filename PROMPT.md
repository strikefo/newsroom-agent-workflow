# The bootstrap prompts

Open Claude Code (the desktop app's Code tab, or `claude` in a terminal) and paste Prompt 1 to set up your machine once. Then use Prompt 2 inside each project you want to bring into the workflow.

Both prompts tell Claude to **inspect existing files, show you a merged version and wait for your OK before writing**. Both stop and tell you what to do for the steps only you can do: signing in, approving plugin installs, and changing GitHub settings.

---

## Prompt 1: set up my machine (run once)

```text
I want to replicate the "Claude Code + Codex review + CI" workflow from
https://github.com/strikefo/newsroom-agent-workflow on this machine.

Clone that repo into a folder of its own (not inside any of my projects)
and read README.md and docs/01-setup.md first. Rule for every step: if a
file already exists, show me a merged version and the diff, and wait for
my OK before writing. Never replace a file of mine wholesale.

1. Check each tool separately and report its version, or that it's
   missing: git, gh (and `gh auth status`), node and npm, python3,
   claude, codex (and `codex login status`).
   - Codex CLI missing: tell me the install command
     (`npm install -g @openai/codex`) and wait for me to run it and
     `codex login`.
   - gh signed out: tell me to run `gh auth login`.

2. Global Claude Code instructions: install templates/CLAUDE.md as
   ~/.claude/CLAUDE.md. If I already have one, merge: keep my existing
   rules and add the "Working Efficiently", "Delivery Workflow",
   "Codex Code Review" and "Fact-checking and published claims" sections.

3. Codex review profile: install templates/codex-review.config.toml as
   ~/.codex/review.config.toml. Leave ~/.codex/config.toml alone: the
   profile only layers on top of it.

4. Claude Code settings: compare templates/claude-settings.json with
   ~/.claude/settings.json and propose only the additions. Don't remove
   anything I have.

5. Skills: create ~/.claude/skills and ~/.codex/skills if needed, copy
   skills/verifying-investigative-claims into both, confirm
   ~/.claude/skills/verifying-investigative-claims/SKILL.md exists, and
   run the skill's tests with
   `python3 ~/.claude/skills/verifying-investigative-claims/scripts/test_validate_claim_ledger.py`.

6. Plugins: I need Superpowers (claude-plugins-official) and
   journalism-core (jamditis/claude-skills-journalism) in Claude Code,
   and journalism-core in Codex. Print the exact commands from
   docs/01-setup.md, saying where I type each one, then wait for me to
   say they're done and confirm the skills show up.

7. Finish with a checklist of what's installed, what I still need to
   do myself, and one paragraph on how the loop works.
```

---

## Prompt 2: bring a project into the workflow (run in each repo)

Open Claude Code in the **project's** folder (not the guide's) and paste:

```text
Bring this repository into the Claude Code + Codex review + CI workflow
from https://github.com/strikefo/newsroom-agent-workflow. Read its
docs/04-ci-and-branch-protection.md and
docs/05-journalism-verification.md first (clone it somewhere outside this
project if you need the template files). Work on a new branch. Don't push,
merge, or change any GitHub setting until I say so. If a file you'd write
already exists, show me a merged version and the diff and wait for my OK;
keep every existing project rule.

1. Read the README and any existing CLAUDE.md / AGENTS.md. Work out how
   this project runs its tests, builds, and deploys. Ask me about anything
   you can't find.

2. Write or extend AGENTS.md from the guide's templates/AGENTS.md: what
   the project is, the real test/build/deploy commands, where secrets live
   (never the secrets themselves), the ground rules and the high-risk list.
   If the project publishes factual claims (stories, charts, dashboards,
   timelines, records data), keep and adapt the "Verification rules"
   section; otherwise remove it. If CLAUDE.md doesn't already include
   AGENTS.md, add the line `@AGENTS.md` to it so Claude Code and Codex
   read the same rules.

3. CI: add .github/workflows/verify.yml adapted from the guide's
   templates/github/workflows/verify.yml so it runs this project's real
   tests using fixtures, with no secrets or live services. For a project
   that publishes claims, copy the ledger CSVs into reporting/ and the
   validator into scripts/ so CI can run it. Remove the placeholder rows
   and leave the headers. Don't ask me to paste real claims or sources
   into this chat: tell me the ledger step will fail until I enter, myself,
   a first claim and its matching source row (both cleared to be shared
   with Claude, Codex and this repository) and the validator passes
   locally. For a project that doesn't publish
   claims, delete the ledger step. Check no existing workflow already has a job named "verify".
   Add .github/pull_request_template.md from the template.

4. Run the tests locally and make sure they pass. If there are no tests,
   say so and propose the smallest useful set, starting with whatever
   calculates or transforms data that ends up published.

5. Commit, then run the Codex review on the branch as described in my
   global CLAUDE.md, fix real findings, and re-review until clean.

6. Show me the exact `gh` commands to open the PR and, once the workflow
   has run once, to make main require both a pull request and the
   `verify` check. If main already has protection or rulesets, show me
   what's there, add only whichever of those two is missing, and keep
   everything else. Tell me if my account, or admins in general, can
   bypass those rules, and ask before changing that. Wait for my approval: branch protection is
   high-risk.
```

---

## Prompt 3: what a normal request looks like afterwards

Once both are set up you don't need to describe the workflow in every request: the global `CLAUDE.md` tells Claude Code to run it. A normal request is just the task plus anything unusual:

```text
Add a "last verified" date to each timeline entry, from the claim
ledger's reviewed_at. Only claims that are both publishable and approved
appear in the public export; everything else shows "unverified" on the
internal view and is left out of the export. Ship it.
```

More examples are in [`docs/06-daily-prompts.md`](docs/06-daily-prompts.md).
