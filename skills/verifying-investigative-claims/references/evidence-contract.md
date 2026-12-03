# Evidence Contract

Use these fields when a reporting project needs an auditable fact base.

## Source ledger

Create one row per retained artifact.

| Field | Contract |
| --- | --- |
| `source_id` | Stable project-local ID. Never recycle it. |
| `title` | Human-readable document, dataset, interview, email, image, or webpage title. |
| `source_type` | Actual artifact type: PDF, spreadsheet, webpage snapshot, database export, transcript, recording, email, image, or other record. |
| `publisher_or_custodian` | Agency, court, company, interviewee, reporter, or archive responsible for the source. |
| `original_location` | Original URL, records-production identifier, database table/export ID, or physical-record reference. |
| `retrieved_at` | ISO-8601 retrieval or receipt time. |
| `sha256` | SHA-256 of the exact retained bytes. Hash exported webpages or query results, not merely their URLs. |
| `stored_copy` | Stable local/archive path. Do not depend on an external URL remaining unchanged. |
| `parent_source_id`, `derivation` | For OCR, cleaned data, transcripts, exports, and other derived artifacts, identify the parent artifact and deterministic production method. |
| `source_status` | `verified-copy`, `provisional`, `missing`, or `superseded`. |
| `notes` | Access limits, redactions, OCR quality, confidentiality, or replacement history. |

Keep originals immutable. Make OCR, cleaned data, redactions, and analysis tables separate derived artifacts with their own hashes and a recorded parent source.

## Claim ledger

Create one row per claim-to-evidence link. Repeat a `claim_id` when several sources support or contradict the same claim; give each row a unique `evidence_id`.

| Field | Contract |
| --- | --- |
| `claim_id` | Stable ID for one atomic, publication-facing assertion. |
| `evidence_id` | Unique link between the claim and one source. |
| `claim_text` | Exact proposed wording, not a topic label. Split sentences with independently checkable clauses. |
| `claim_type` | `direct`, `derived`, `attributed`, or `characterization`. |
| `publication_status` | `draft`, `publishable`, `blocked`, or `withdrawn`. |
| `source_id` | Existing source-ledger ID. |
| `source_locator` | Exact coordinate that a second person can reopen. |
| `source_excerpt_or_value` | Minimal quoted text, observed value, or formula inputs. |
| `transformation` | Direct transcription or reproducible formula/query/code and assumptions. |
| `reviewer`, `reviewed_at`, `review_status` | Named human decision and timestamp; status is `pending`, `approved`, `rejected`, or `needs-work`. |
| `notes` | Conflicts, limitations, scope, denominator, methodology, or follow-up. |

## Locator patterns

- PDF: retained filename and SHA-256, PDF page and printed page if different, section/table/figure, row/column, and short excerpt.
- Spreadsheet: retained filename and SHA-256, workbook sheet, exact cell/range, original value/formula, and merged/hidden/filter state when material.
- Web: URL, retrieval time, retained snapshot hash, heading/paragraph or structured-data path.
- Database: snapshot/export ID and hash, table/version, runnable query, parameters, and result-row key.
- Recording/transcript: retained file hash, speaker, timestamp or transcript page/line, and whether the quote was checked against audio.
- Image/scanned record: retained file hash, image/page number, bounding description, and manual visual check when OCR was used.
- Interview or observation: date/time, participants/location, recording/notes identifier, exact timestamp/page, and reporter confirmation.

## Evidence strength and conflicts

Separate these questions:

1. Does the artifact say or show this?
2. Is the artifact authoritative for the proposition?
3. Does another credible source conflict?
4. Does the proposed wording overstate scope, causation, intent, trend, or certainty?

Record conflicting evidence as another evidence row. Do not erase it by choosing the preferred number. A source can be authentic yet incomplete, self-interested, mistaken, superseded, or outside the claim's scope.

## Human review states

- `pending`: no editorial decision.
- `approved`: a named human reopened the evidence, checked the wording and calculation, and accepted the claim for the stated context.
- `needs-work`: evidence exists but wording, scope, calculation, or conflict resolution is incomplete.
- `rejected`: the proposed claim is not supported.

Automation validates completeness; it does not approve truth. Only a human changes a claim to `publishable` with `approved` review status.
