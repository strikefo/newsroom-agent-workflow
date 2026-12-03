---
name: verifying-investigative-claims
description: Use when researching, fact-checking, analyzing records, or building journalism and investigative reporting products whose claims, numbers, charts, quotations, or findings must be traceable to source documents such as spreadsheets, PDFs, databases, webpages, interviews, images, or public records.
---

# Verifying Investigative Claims

## Overview

Build a reporting record in which every factual output has two proofs: technical reproducibility and a precise source coordinate. Human editors retain the decision to publish; automation may collect, organize, calculate, and validate, but never self-approve a fact.

**Core rule:** No claim is publication-ready until another person can reopen the retained source, reach the cited page/cell/timestamp/row, reproduce any transformation, see conflicts and limits, and review the exact proposed wording.

## Required deliverables

For any nontrivial reporting project, maintain:

1. A source ledger identifying the exact retained bytes, provenance, retrieval time, checksum, and stored copy.
2. A claim ledger linking each atomic factual assertion to exact evidence, transformation, status, and named human review.
3. Reproducible analysis: scripts, queries, formulas, parameters, environment/version notes, and validation output.
4. An issues log for conflicts, missing records, ambiguous definitions, OCR uncertainty, methodology changes, and unresolved questions.
5. A publication audit stating what is approved, blocked, provisional, corrected, or outside scope.

Copy `assets/source-ledger.csv`, `assets/claim-ledger.csv`, and `assets/issues-log.csv` into the project. Delete their placeholder rows before entering real reporting (an empty claim ledger fails validation until the first real claim is added). For CI, also commit `scripts/validate_claim_ledger.py` into the project so the runner can find it. Read `references/evidence-contract.md` before designing schemas, source inspectors, exports, or review interfaces.

Use the template columns exactly. Give every evidence row a unique `evidence_id` and an existing `source_id`; when an artifact has not been obtained, create a source row with `source_status=missing` instead of using `none` or leaving the linkage blank.

## Workflow

### 1. Define the claim before collecting proof

Break prose, charts, labels, tooltips, headlines, and summaries into atomic claims. Record the exact proposed wording. Separate direct source statements, derived calculations, attributed assertions, and interpretive characterizations.

Define the unit, population, denominator, geography, period, comparison, and meaning of missing versus zero. Treat changes in definitions or collection methods as comparability boundaries.

### 2. Preserve the source

Retain the exact original artifact before transformation. Record its source ID, custodian, original location, retrieval time, SHA-256, and immutable stored copy. Preserve replacement versions separately; never overwrite evidence in place.

Treat OCR, extracted tables, cleaned spreadsheets, transcripts, screenshots, and database exports as derived artifacts. Record the parent source and deterministic production method. OCR or parsed text is a navigation aid until checked against the visible original.

Respect source agreements, confidentiality, legal constraints, and access controls. Do not put sensitive source material into public repositories or third-party services without authorization.

### 3. Pin exact evidence

Use the narrowest locator a second reviewer can reopen:

- Spreadsheet: workbook, sheet, exact cell/range, raw value/formula, relevant filters or hidden state.
- PDF: retained copy, PDF and printed page, table/figure/section, row/column, short excerpt.
- Web/database: retained snapshot or export, retrieval/version, structured path or runnable query and result key.
- Interview/audio/image: recording or notes ID, timestamp/page/line or image region, speaker/custodian, and manual check.

Never cite only a homepage, search result, Slack message, chart screenshot, or secondary summary when the underlying record is available.

### 4. Make transformations reproducible

Store the exact numerator, denominator, formula, join keys, filters, exclusions, query, code commit, parser/tool version, and rounding rule. Reconcile derived totals to source presentation totals when they should agree. If they do not, preserve both values and open an issue; do not silently select one.

Use deterministic code for extraction and calculations when practical. Test representative rows and boundary cases, and independently reopen sampled source coordinates. For public data tools, make every displayed number and export row resolve to its evidence record.

### 5. Test the proposition, not just the citation

Ask whether the artifact supports the proposed wording and scope. Check source authority, alternative explanations, contradictory records, missing context, denominator shifts, duplicate categories, later corrections, and whether correlation is being stated as causation.

Search for disconfirming evidence. Record credible conflicts as evidence rows instead of burying them in prose. Attribute claims when the source establishes only that a person or institution said something.

### 6. Require human review

Present the human reviewer with the exact claim, source excerpt/value, direct link or stored artifact, locator, transformation, conflicts, and limitations. The reviewer must reopen the evidence and record name, timestamp, and decision.

Only a human may set `review_status=approved` and `publication_status=publishable`. A deadline, prior layout work, executive preference, prior publication, or a plausible number does not substitute for review.

### 7. Fail closed and preserve corrections

If source identity, exact locator, formula inputs, scope, conflict resolution, or human approval is missing, set the claim to `blocked` or `draft`. Keep the last verified public output rather than replacing it with ambiguous data.

Preserve superseded sources, previous calculations, review decisions, publication versions, and correction history. Re-run validation after source replacements, parser changes, edits to claim wording, or updated data.

## Validation gate

Run from this skill's folder (or point at wherever the script is committed in the project):

```bash
python3 scripts/validate_claim_ledger.py \
  path/to/claim-ledger.csv \
  --sources path/to/source-ledger.csv \
  --check-files
```

The validator checks CSV structure (missing or duplicate columns, ragged rows, encoding), unique evidence/source IDs, SHA-256 format, source and parent-source references, ISO-8601 timestamps, allowed states, and recorded approval for publishable claims. With `--check-files` it reopens each `stored_copy` (relative to the source ledger's folder, or a folder you give) and recomputes its SHA-256; without it, hashes are only checked for format.

It does not determine truth or replace editorial review. Reviewer names and timestamps are self-reported, an approval is not automatically invalidated when the claim wording changes later (re-review by hand after any edit), and `issues-log.csv` is not read: open issues are for the editor to weigh.

Before handoff, report:

- counts of claims by `publishable`, `draft`, `blocked`, and `withdrawn`;
- claims without approved review;
- unresolved conflicts and missing artifacts;
- calculations actually reproduced and source coordinates sampled;
- the boundary of what was not verified.

## Quick reference

| Output | Minimum proof |
| --- | --- |
| Direct number | Verified artifact, exact locator, original value, human approval |
| Derived metric | All source inputs, formula/query/code, reproduced result, human approval |
| Quote | Original recording/document, timestamp/page/line, transcript check, human approval |
| Trend or comparison | Comparable definitions/periods, source points, boundary analysis, calculation |
| Characterization | Identified supporting evidence, counterevidence search, appropriately scoped wording |
| Dashboard/chart | Evidence link per number, immutable source version, deterministic build, fail-closed state |

## Red flags

- “The source probably means…”
- A number traceable only to chat, memory, a screenshot, or copied prose
- OCR treated as ground truth without checking the image
- A chart or dashboard value with no row/cell-level lineage
- A calculated result without inputs, formula, filters, or denominator
- Conflicting sources collapsed into one clean number
- “Verified” meaning only that code ran or a citation exists
- AI-generated prose or summaries treated as evidence
- Human approval inferred from silence, schedule pressure, or prior publication

Any red flag means the affected claim remains non-publishable until resolved and recorded.

## Common rationalizations

| Rationalization | Required response |
| --- | --- |
| “The citation is authoritative.” | Verify that the exact source coordinate supports the exact proposition. |
| “The math is obvious.” | Record inputs, formula, units, rounding, and reproduction evidence. |
| “OCR is close enough.” | Reopen the image or mark the claim blocked. |
| “The editor already approved the story.” | Obtain claim-level evidence review for changed or newly introduced facts. |
| “We can fix it after launch.” | Publish only the verified subset; preserve unresolved claims as blocked. |
| “Two sources agree.” | Confirm independence and trace both to their underlying records. |
