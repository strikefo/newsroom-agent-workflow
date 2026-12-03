# 5. Verification for journalism code

A normal software bug makes a page break. A newsroom bug makes a page *wrong*, and readers can't tell. Code review and CI catch the first kind. This page is about the second.

## The core rule

> No claim is publication-ready until another person can reopen the retained source, reach the cited page, cell, timestamp or row, reproduce any calculation, see the conflicts and limits, and review the exact wording.

Automation collects, organizes, calculates and validates. **Only a named human approves a fact.** Passing tests, a clean Codex review, a deadline or "we published it before" is not approval.

## The ledgers

From [`skills/verifying-investigative-claims`](../skills/verifying-investigative-claims). Copy the three CSVs from its `assets/` into your project (for example `reporting/`).

| File | One row per | Key fields |
| --- | --- | --- |
| `source-ledger.csv` | retained artifact (PDF, spreadsheet, web snapshot, recording, export) | `sha256` of the exact bytes, `stored_copy`, `retrieved_at`, `source_status` (`verified-copy`, `provisional`, `missing`, `superseded`) |
| `claim-ledger.csv` | claim-to-evidence link | exact `claim_text`, `claim_type` (`direct`, `derived`, `attributed`, `characterization`), `source_locator`, `transformation`, `reviewer`, `review_status`, `publication_status` |
| `issues-log.csv` | conflict, gap or open question | what's unresolved and who owns it |

A worked example with one approved claim, one draft calculation and one claim blocked on an outstanding records request is in [`examples/`](../examples). Validate with:

```bash
python3 skills/verifying-investigative-claims/scripts/validate_claim_ledger.py \
  examples/claim-ledger.csv --sources examples/source-ledger.csv
```

The validator checks structure, IDs, hashes, links and that every `publishable` claim has a verified-copy source and a recorded human approval. It **cannot tell whether a claim is true**. That's the editor's job, and the ledger makes it fast.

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

A model's summary of a document is a pointer to where to look, never the source. Quote the document, not the summary. For reader-facing copy, run `ai-writing-detox` (journalism-core) or `humanizer` and then have a human edit it.
