## What and why

<!-- One paragraph. Link the issue or editor's request. -->

## Risk

<!-- low / high, and why. High = auth, payments, secrets, CI, migrations,
     infra/DNS, destructive data, live sends, or anything that changes what
     readers see. High-risk PRs wait for a human to approve the merge. -->

## Tests

<!-- Commands run and results. -->

## Codex review

Reviewed head SHA: `<sha>`  <!-- merge with: gh pr merge --match-head-commit <sha>; this refuses the merge if the PR head moved after review -->
Merge commit (fill in after merge): `<sha>`

<!-- Only if this project allows it AND you're using the exemption (a pure data correction, no code,
     no Codex review): replace this whole Codex review section with
     Editor-approved head SHA: `<sha>`, approved by <name> at <time>.
     Otherwise keep the review record above. -->

| Round | Scope | Findings | Disposition |
| --- | --- | --- | --- |
| 1 | `--base main` | | |
| 2 | `--commit <fix sha>` (single fix) or `--base main` (after rebase/several commits) | | |

## Verification (journalism projects)

<!-- Claim ledger validated? Claims added/changed and their status
     (draft/blocked/publishable)? Which human approved publishable ones?
     What was NOT verified? -->

## Deploy and live check

<!-- How it was deployed and what was checked live afterwards. Docs updated. -->
