# 5. Verification for journalism code

A normal software bug makes a page break. A newsroom bug makes a page *wrong*, and readers can't tell. Code review and CI catch the first kind. This page is about the second.

## The core rule

> No claim is publication-ready until another person can reopen the retained source, reach the cited page, cell, timestamp or row, reproduce any calculation, see the conflicts and limits, and review the exact wording.

Automation collects, organizes, calculates and validates. **Only a named human approves a fact.** Passing tests, a clean Codex review, a deadline or "we published it before" is not approval.

## The ledgers

From [`skills/verifying-investigative-claims`](../skills/verifying-investigative-claims). Copy the three CSVs from its `assets/` into your project (for example `reporting/`) and delete their placeholder rows. For CI, also copy `scripts/validate_claim_ledger.py` into the project's `scripts/`.

| File | One row per | Key fields |
| --- | --- | --- |
| `source-ledger.csv` | retained artifact (PDF, spreadsheet, web snapshot, recording, export) | `sha256` of the exact bytes, `stored_copy`, `retrieved_at`, `source_status` (`verified-copy`, `provisional`, `missing`, `superseded`) |
| `claim-ledger.csv` | claim-to-evidence link | exact `claim_text`, `claim_type` (`direct`, `derived`, `attributed`, `characterization`), `source_locator`, `transformation`, `reviewer`, `review_status`, `publication_status` |
| `issues-log.csv` | conflict, gap or open question | what's unresolved and who owns it |

A worked example with one approved claim, one draft calculation and one claim blocked on an outstanding records request is in [`examples/`](../examples) (see its README). From the guide's folder, validate with:

```bash
python3 skills/verifying-investigative-claims/scripts/validate_claim_ledger.py \
  examples/claim-ledger.csv --sources examples/source-ledger.csv
```

The validator checks the ledgers are complete and consistent: columns, IDs, links between claims and sources, timestamp format, allowed statuses, and that every `publishable` claim points at a source marked `verified-copy` and has a reviewer, time and `approved` status. Add `--check-files` to have it reopen each retained copy and recompute its SHA-256; without that, it only checks a hash *looks* like one.

What it can't do:

- Tell whether a claim is true. That's the editor's job; the ledger makes it fast.
- Prove a person really reviewed something. Names and timestamps are typed in.
- Notice that claim wording changed after approval. Any edit to an approved claim needs a fresh human review; reset its status when you change it.
- Weigh open issues. It doesn't read `issues-log.csv`.
- Check your public export. Test the export itself: only claims that are both `publishable` and `approved`, with the approved wording, should appear.

CI only sees what's in the repository, and retained source files often shouldn't be there. So add a pre-publication step that runs on a machine allowed to read the retained copies, and make publishing stop if it fails:

```bash
python3 scripts/validate_claim_ledger.py reporting/claim-ledger.csv --sources reporting/source-ledger.csv --check-files /path/to/retained-sources
```

## Rules that go in every newsroom repo's AGENTS.md

These come from building real newsroom tools with this loop. The [`AGENTS.md` template](../templates/AGENTS.md) has them ready to adapt.

1. **Fixtures from real responses.** Every parser is tested against a real response from the real source, saved in `tests/fixtures/` with personal data removed. Docs lie: APIs return different shapes, time zones, caps and status values than documented. Record each surprise in the AGENTS.md Status section ("GA4's `dateHour` is in the property's time zone, not UTC"; "the API caps `limit` at 100 and ignores `limit=all`").
2. **Say what has been verified.** The Status section separates "verified against a real source (version, date, fixture)" from "tested against fakes only". Claude reads it at the start of every session.
3. **Never show sample data as live.** Demo and fixture data always carry a visible SAMPLE badge.
4. **Read-only by default.** List which systems the code may write to. Everything else is GET only.
5. **Originals are immutable.** Keep the original bytes and their hash. OCR, cleaned tables, transcripts and redactions are derived artifacts with their own hashes and a parent ID. OCR is a navigation aid until checked against the image.
6. **Calculations are code.** Every derived number comes from a script with its inputs, filters, denominator and rounding rule. Reconcile to the source's own totals; if they disagree, keep both and open an issue.
7. **Fail closed.** Missing source, locator, calculation or approval: the item is excluded or marked unverified, and the last verified output stays up.
8. **Conflicts are evidence.** A contradicting source is another evidence row, not something to quietly drop.
9. **Secrets and sources stay home.** Keys in the Keychain or env vars, never in code, fixtures, logs or PRs. Confidential documents, unpublished drafts and embargoed material never go into review packets, issues, commit messages or third-party tools.

## Where the AI review loop fits, and where it doesn't

| Codex review catches | Codex review doesn't catch |
| --- | --- |
| The filter applied after the aggregate | Whether the agency's own table is wrong |
| A date boundary off by one day | Whether "doubled" is fair wording for 100 → 198 |
| Draft rows leaking into the public export | Whether the source is authoritative for the claim |
| An unescaped field in a template | Whether a quote matches the recording |

The left column is code review. The right column is editing. Ask Claude for help with the right column (a verification pass, a counter-evidence search, a denominator check) but the answer goes into the ledger for a human to sign off, not straight into the story.

## A verification pass prompt

Run this only where your newsroom allows the draft and sources to be read by the AI provider.

```text
Use the verifying-investigative-claims skill. Read draft/story.md and
reporting/claim-ledger.csv. Break the draft into atomic claims and list
any claim with no ledger row, any ledger row whose wording no longer
matches the draft, and any derived number you can't reproduce from the
script and source. For each derived number, re-run the calculation and
show inputs and output. Search the sources folder for anything that
contradicts a claim and add it as an evidence row. Don't change any
review_status or publication_status. Finish with counts by status and a
list of what you could not verify.
```

## AI text is not evidence

A model's summary of a document is a pointer to where to look, never the source. Quote the document, not the summary. For reader-facing copy, run `ai-writing-detox` (journalism-core) and then have a human edit it.
