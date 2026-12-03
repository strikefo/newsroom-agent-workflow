# 6. Day-to-day prompts

With the global `CLAUDE.md` in place, the loop runs on its own. Your prompts get to be about the work. What makes a good one:

- **The outcome, not the steps.** "Readers should see when each entry was last verified" beats "add a column".
- **What correct looks like.** Name the edge cases: missing data, a source that disagrees, the time zone.
- **The release boundary.** "Ship it" (go all the way through merge and deploy), "open a PR and stop", or "don't push".
- **What's off limits.** "Don't touch the subscriber list", "read-only against the CMS".

## Examples

**New feature, all the way through**

```text
Add a "last verified" date to each timeline entry from the claim ledger's
reviewed_at. Only entries whose claims are both publishable and approved go
in the public CSV export; the rest show "unverified" on the internal view.
Add tests with draft, blocked and edited claims. Ship it.
```

**Bug that might be a data problem**

```text
The dashboard says 412 for October but the agency's PDF says 409. Find out
why before changing anything. If it's our code, fix it with a test using
the real October response as a fixture. If it's the source, open an issue
in the issues log and tell me. Don't push.
```

**Connecting a new source**

```text
Connect the state court records API. Read-only. Save one real response per
endpoint as a fixture with names and case numbers replaced, make the parser
match the real shape, and add what you learned to the Status section of
AGENTS.md. Open a PR and stop: I want to look before it merges.
```

**Pre-publication check**

```text
Run a verification pass on draft/investigation.md against the ledgers.
Don't change any statuses. Give me the list of claims that aren't
publishable yet and why.
```

**Big or fuzzy idea**

```text
I want a tool that tracks our open FOIA requests and nags us at the legal
deadline. Brainstorm it with me first: what it tracks, where it runs, who
gets the alerts. Don't write code until we agree on a plan.
```

**Two things at once**

```text
In separate sessions: (1) upgrade the chart library and fix whatever breaks,
(2) add CSV export to the records page. Each on its own branch and PR.
```

## Habits that pay off

- **Let it finish the loop.** Interrupting after "tests pass" skips the review. If you're short on time, say "open the PR and stop" instead.
- **Read the review table in the PR.** It tells you what Codex flagged and why Claude declined anything. That's where you learn what kind of bugs your project has.
- **Correct it once, in writing.** When Claude gets something wrong that it will get wrong again, ask it to add the rule to `AGENTS.md` (project) or `~/.claude/CLAUDE.md` (everywhere).
- **Keep sessions focused.** One task per session. Start a new one for unrelated work so the context stays clean and cheap.
- **Check live, not just CI.** CI proves the tests pass. Only loading the real page proves readers see the right thing.
