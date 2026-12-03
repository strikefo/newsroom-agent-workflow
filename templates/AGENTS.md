<!--
  Per-project instructions for coding agents. Put this at the repo root as
  AGENTS.md (Codex reads it) and add a CLAUDE.md containing only "@AGENTS.md"
  (Claude Code reads that). One file, two agents, same rules.
  Replace every <ANGLE-BRACKET> placeholder. Delete sections that don't apply.
-->

# <Project name>: notes for coding agents

<One paragraph: what this is, who uses it, where it runs, what it publishes.>
Read `README.md` and `docs/<ENGINEERING or DEVELOPER-GUIDE>.md` first.

## Ground rules

- Keep it small: <stack and allowed dependencies>. Ask before adding a framework, service or dependency.
- <Read-only / write> access: <which external systems the code may write to, and which it may only read>.
- Secrets come from <Keychain / env vars / secret manager>. They never go in code, config files, logs, fixtures, PR bodies or chat.
- Never show sample data as live. Demo or fixture data always carries a visible SAMPLE label.
- <Design or editorial rules the agent would otherwise get wrong: colours, layout, house style, naming.>

## Verification rules (for anything that publishes claims)

- Every published number, quote, date, name and characterization traces to a row in `<ledger path>/claim-ledger.csv` with an exact source locator (page, cell, timestamp, row key). Use the `verifying-investigative-claims` skill.
- Original sources live in `<sources path>` and are never edited in place. OCR, cleaned tables and transcripts are derived artifacts with their own hashes.
- Calculations are code, not hand edits: `<script or notebook path>`. A derived number in the output must be reproducible from the script plus the source.
- Parsers are tested against **real responses** saved as fixtures in `tests/fixtures/`, with personal data removed. Record in the Status section below which APIs/sources have been verified against real data and what surprised you.
- Fail closed: missing source, locator or approval means the item is excluded from the public output or shown as unverified, never filled with a guess.
- Only a named human sets a claim to `publishable`. Agents may set `draft`, `blocked` and `needs-work`.
- Confidential sources, unpublished drafts and embargoed material never go into review packets, issues, PRs, commit messages or third-party tools.
- `python3 <path>/validate_claim_ledger.py <claims.csv> --sources <sources.csv>` must pass before a publish step.

## High-risk changes (ask before merging)

In addition to the global list (auth, payments, secrets, CI, migrations, infra/DNS, destructive data, live email):

- <Anything that changes what readers see on the live site>
- <Anything that deletes or rewrites source data or the claim ledger>
- <Anything that sends to subscribers, social accounts or partner newsrooms>

## Status

Keep this current; it's how the next session knows what is real.

- **Verified against a real source:** <source/API, version, date, fixture path, any gotcha found>.
- **Built and tested against fakes only:** <component>.
- **Not started:** <component>.

## Commands

- Tests: `<command>`
- Run locally / demo mode: `<command>`
- Validate claims: `<command>`
- Deploy: `<command or runbook link>`
- Release: `main` is protected. Changes go through a PR and must pass the `Verify` check before merging. Merge with `gh pr merge --match-head-commit <reviewed SHA>`.
