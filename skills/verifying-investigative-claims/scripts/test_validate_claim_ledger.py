#!/usr/bin/env python3
"""Regression tests for validate_claim_ledger.py."""

import csv
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_claim_ledger.py")
FIELDS = [
    "claim_id",
    "evidence_id",
    "claim_text",
    "claim_type",
    "publication_status",
    "source_id",
    "source_locator",
    "source_excerpt_or_value",
    "transformation",
    "reviewer",
    "reviewed_at",
    "review_status",
    "notes",
]
SOURCE_FIELDS = [
    "source_id",
    "title",
    "source_type",
    "publisher_or_custodian",
    "original_location",
    "retrieved_at",
    "sha256",
    "stored_copy",
    "source_status",
    "notes",
]


class LedgerValidatorTests(unittest.TestCase):
    def run_validator(self, rows, sources=None):
        with tempfile.TemporaryDirectory() as temp_dir:
            ledger = Path(temp_dir) / "claims.csv"
            source_ledger = Path(temp_dir) / "sources.csv"
            with ledger.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(rows)
            with source_ledger.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=SOURCE_FIELDS)
                writer.writeheader()
                writer.writerows(
                    sources
                    if sources is not None
                    else [
                        {
                            "source_id": "S-001",
                            "title": "Inspector General report",
                            "source_type": "pdf",
                            "publisher_or_custodian": "Inspector General",
                            "original_location": "https://example.test/report.pdf",
                            "retrieved_at": "2026-07-27T14:00:00Z",
                            "sha256": "a" * 64,
                            "stored_copy": "sources/a.pdf",
                            "source_status": "verified-copy",
                            "notes": "",
                        },
                        {
                            "source_id": "S-002",
                            "title": "Workbook",
                            "source_type": "spreadsheet",
                            "publisher_or_custodian": "Agency",
                            "original_location": "https://example.test/data.xlsx",
                            "retrieved_at": "2026-07-27T14:00:00Z",
                            "sha256": "b" * 64,
                            "stored_copy": "sources/b.xlsx",
                            "source_status": "verified-copy",
                            "notes": "",
                        },
                        {
                            "source_id": "S-003",
                            "title": "Draft table",
                            "source_type": "spreadsheet",
                            "publisher_or_custodian": "Agency",
                            "original_location": "https://example.test/draft.xlsx",
                            "retrieved_at": "2026-07-27T14:00:00Z",
                            "sha256": "c" * 64,
                            "stored_copy": "sources/c.xlsx",
                            "source_status": "verified-copy",
                            "notes": "",
                        },
                    ]
                )
            return subprocess.run(
                [
                    "python3",
                    str(SCRIPT),
                    str(ledger),
                    "--sources",
                    str(source_ledger),
                    "--json",
                ],
                check=False,
                capture_output=True,
                text=True,
            )

    def test_accepts_a_traceable_human_approved_claim(self):
        result = self.run_validator(
            [
                {
                    "claim_id": "C-001",
                    "evidence_id": "E-001",
                    "claim_text": "The report lists 1,240 reviewed cases.",
                    "claim_type": "direct",
                    "publication_status": "publishable",
                    "source_id": "S-001",
                    "source_locator": "report.pdf p. 47, table 6, total row",
                    "source_excerpt_or_value": "1,240",
                    "transformation": "direct transcription",
                    "reviewer": "J. Reporter",
                    "reviewed_at": "2026-07-27T15:00:00Z",
                    "review_status": "approved",
                    "notes": "",
                }
            ]
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "valid")

    def test_rejects_publishable_claim_without_exact_locator_or_review(self):
        result = self.run_validator(
            [
                {
                    "claim_id": "C-002",
                    "evidence_id": "E-002",
                    "claim_text": "Complaints doubled.",
                    "claim_type": "derived",
                    "publication_status": "publishable",
                    "source_id": "S-002",
                    "source_locator": "",
                    "source_excerpt_or_value": "100; 200",
                    "transformation": "",
                    "reviewer": "",
                    "reviewed_at": "",
                    "review_status": "pending",
                    "notes": "",
                }
            ]
        )
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "invalid")
        self.assertIn("source_locator", payload["errors"][0]["missing"])
        self.assertIn("transformation", payload["errors"][0]["missing"])
        self.assertIn("human approval", " ".join(payload["errors"][0]["problems"]))

    def test_rejects_duplicate_evidence_ids_and_unknown_statuses(self):
        base = {
            "claim_id": "C-003",
            "evidence_id": "E-003",
            "claim_text": "A claim.",
            "claim_type": "direct",
            "publication_status": "draft",
            "source_id": "S-003",
            "source_locator": "Sheet1!B4",
            "source_excerpt_or_value": "9",
            "transformation": "direct transcription",
            "reviewer": "",
            "reviewed_at": "",
            "review_status": "pending",
            "notes": "",
        }
        rows = [base, {**base, "review_status": "rubber-stamped"}]
        result = self.run_validator(rows)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        messages = json.dumps(payload)
        self.assertIn("duplicate evidence_id", messages)
        self.assertIn("unknown review_status", messages)

    def test_rejects_publishable_claim_with_missing_or_unverified_source(self):
        row = {
            "claim_id": "C-004",
            "evidence_id": "E-004",
            "claim_text": "The table reports 9.",
            "claim_type": "direct",
            "publication_status": "publishable",
            "source_id": "S-404",
            "source_locator": "Sheet1!B4",
            "source_excerpt_or_value": "9",
            "transformation": "direct transcription",
            "reviewer": "J. Reporter",
            "reviewed_at": "2026-07-27T15:00:00Z",
            "review_status": "approved",
            "notes": "",
        }
        result = self.run_validator([row], sources=[])
        self.assertEqual(result.returncode, 1)
        self.assertIn("unknown source_id", result.stdout)

    def test_accepts_blocked_claim_tracking_a_missing_artifact(self):
        claim = {
            "claim_id": "C-005",
            "evidence_id": "E-005",
            "claim_text": "The missing appendix reports nine cases.",
            "claim_type": "attributed",
            "publication_status": "blocked",
            "source_id": "S-005",
            "source_locator": "Appendix A, reported but not obtained",
            "source_excerpt_or_value": "9 (unverified report)",
            "transformation": "none; artifact not obtained",
            "reviewer": "",
            "reviewed_at": "",
            "review_status": "pending",
            "notes": "Do not publish until Appendix A is obtained.",
        }
        source = {
            "source_id": "S-005",
            "title": "Missing Appendix A",
            "source_type": "pdf",
            "publisher_or_custodian": "Agency",
            "original_location": "records request item 17",
            "retrieved_at": "",
            "sha256": "",
            "stored_copy": "",
            "source_status": "missing",
            "notes": "Requested, not received.",
        }
        result = self.run_validator([claim], sources=[source])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
