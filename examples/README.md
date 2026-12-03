# Worked example (fictional)

Everything here is made up: the county, the report, the numbers and the people. The source file paths and SHA-256 values are illustrative, so there is nothing to reopen; in a real project they point at retained copies you can re-hash with `--check-files`.

| Claim | Status | Why |
| --- | --- | --- |
| C-001 average daily population 412 | `publishable` / `approved` | Direct transcription from a verified copy, signed off by a named editor |
| C-002 rose 9% | `draft` / `pending` | Calculation recorded, but no editor has reviewed it yet |
| C-003 37 deaths | `blocked` / `pending` | Only a secondhand description (E-003); the appendix itself (E-004, S-002) hasn't been received. Tracked in `issues-log.csv` as I-001 |

Run from the repository root:

```bash
python3 skills/verifying-investigative-claims/scripts/validate_claim_ledger.py examples/claim-ledger.csv --sources examples/source-ledger.csv
```

Expected output: `VALID: 4 evidence row(s), 2 source(s)`. "Valid" means the ledger is complete and consistent, not that the claims are true. Only C-001 may appear in anything published.
