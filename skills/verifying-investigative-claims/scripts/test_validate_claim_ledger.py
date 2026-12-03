#!/usr/bin/env python3
"""Regression tests for validate_claim_ledger.py."""

import csv
import json
import os
import subprocess
import sys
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
                    sys.executable,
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

    def test_rejects_publishable_claim_with_unknown_source(self):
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


    def approved_row(self, **overrides):
        row = {
            "claim_id": "C-010",
            "evidence_id": "E-010",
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
        row.update(overrides)
        return row

    def source_row(self, **overrides):
        row = {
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
        }
        row.update(overrides)
        return row

    def run_raw(self, claims_text, sources_text, *extra):
        with tempfile.TemporaryDirectory() as temp_dir:
            claims = Path(temp_dir) / "claims.csv"
            sources = Path(temp_dir) / "sources.csv"
            claims.write_text(claims_text, encoding="utf-8")
            sources.write_text(sources_text, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(claims), "--sources", str(sources), "--json", *extra],
                check=False, capture_output=True, text=True,
            )

    def test_rejects_publishable_claim_with_provisional_source(self):
        result = self.run_validator(
            [self.approved_row()], sources=[self.source_row(source_status="provisional")]
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("verified-copy source", result.stdout)

    def test_rejects_non_iso_review_timestamp(self):
        result = self.run_validator([self.approved_row(reviewed_at="yesterday")])
        self.assertEqual(result.returncode, 1)
        self.assertIn("reviewed_at must be an ISO-8601", result.stdout)

    def test_rejects_approved_review_without_reviewer(self):
        result = self.run_validator(
            [self.approved_row(publication_status="draft", reviewer="")]
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("approved review requires reviewer", result.stdout)

    def test_rejects_empty_claim_ledger(self):
        result = self.run_validator([])
        self.assertEqual(result.returncode, 1)
        self.assertIn("claim ledger has no rows", result.stdout)

    def test_rejects_duplicate_columns_and_ragged_rows(self):
        header = ",".join(FIELDS)
        claims = header + ",claim_text\n" + ",".join(["x"] * (len(FIELDS) + 1)) + "\n"
        sources = ",".join(SOURCE_FIELDS) + "\nS-001,a,b\n"
        result = self.run_raw(claims, sources)
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate columns: claim_text", result.stdout)
        self.assertIn("row 2 has 3 cells", result.stdout)

    def test_rejects_invalid_utf8_with_readable_json(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            claims = Path(temp_dir) / "claims.csv"
            sources = Path(temp_dir) / "sources.csv"
            claims.write_bytes(b"claim_id\n\xff\xfe\n")
            sources.write_text(",".join(SOURCE_FIELDS) + "\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(claims), "--sources", str(sources), "--json"],
                check=False, capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("not valid UTF-8", json.loads(result.stdout)["errors"][0])

    def test_rejects_unknown_parent_source(self):
        fields = SOURCE_FIELDS + ["parent_source_id"]
        sources = ",".join(fields) + "\n" + ",".join(
            [*self.source_row().values(), "S-999"]
        ) + "\n"
        claims = ",".join(FIELDS) + "\n" + ",".join(
            f'"{v}"' for v in self.approved_row().values()
        ) + "\n"
        result = self.run_raw(claims, sources)
        self.assertEqual(result.returncode, 1)
        self.assertIn("unknown parent_source_id", result.stdout)

    def test_blocked_row_may_omit_locator_when_notes_explain(self):
        row = self.approved_row(
            publication_status="blocked", review_status="pending", reviewer="",
            reviewed_at="", source_locator="", source_excerpt_or_value="",
            transformation="", notes="Appendix not yet received.",
        )
        result = self.run_validator([row])
        self.assertEqual(result.returncode, 0, result.stdout)
        result = self.run_validator([{**row, "notes": ""}])
        self.assertEqual(result.returncode, 1)

    def test_rejects_bad_timezone_offset(self):
        result = self.run_validator([self.approved_row(reviewed_at="2026-12-02T15:00:00+01:99")])
        self.assertEqual(result.returncode, 1)
        self.assertIn("reviewed_at must be an ISO-8601", result.stdout)
        for good in ("2026-12-02T15:00:00-05:00", "2026-12-02T15:00:00+01",
                     "2026-12-02T15:00:00+0130", "2026-12-02T15:00:00Z"):
            result = self.run_validator([self.approved_row(reviewed_at=good)])
            self.assertEqual(result.returncode, 0, good + result.stdout)

    def test_rejects_unterminated_quote(self):
        claims = ",".join(FIELDS) + "\n" + ",".join(
            f'"{v}"' for v in self.approved_row().values()
        )[:-1] + "\n"
        sources = ",".join(SOURCE_FIELDS) + "\n" + ",".join(self.source_row().values()) + "\n"
        result = self.run_raw(claims, sources)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("record starting at line 2", result.stdout)

    def test_reports_file_line_after_blank_rows(self):
        bad = self.approved_row(claim_type="opinion")
        claims = ",".join(FIELDS) + "\n\n" + ",".join(f'"{v}"' for v in bad.values()) + "\n"
        sources = ",".join(SOURCE_FIELDS) + "\n" + ",".join(self.source_row().values()) + "\n"
        result = self.run_raw(claims, sources)
        self.assertEqual(json.loads(result.stdout)["errors"][0]["row"], 3)

    def test_rejects_parent_source_cycles(self):
        fields = SOURCE_FIELDS + ["parent_source_id"]
        claims = ",".join(FIELDS) + "\n" + ",".join(
            f'"{v}"' for v in self.approved_row().values()
        ) + "\n"
        self_ref = ",".join(fields) + "\n" + ",".join([*self.source_row().values(), "S-001"]) + "\n"
        result = self.run_raw(claims, self_ref)
        self.assertIn("parent_source_id cycle", result.stdout)
        two = ",".join(fields) + "\n" + ",".join([*self.source_row().values(), "S-002"]) + "\n" + ",".join(
            [*self.source_row(source_id="S-002").values(), "S-001"]) + "\n"
        result = self.run_raw(claims, two)
        self.assertEqual(result.returncode, 1)
        self.assertIn("S-001 -> S-002 -> S-001", result.stdout)

    def test_reports_each_cycle_once(self):
        fields = SOURCE_FIELDS + ["parent_source_id"]
        claims = ",".join(FIELDS) + "\n" + ",".join(
            f'"{v}"' for v in self.approved_row().values()
        ) + "\n"
        # S-001 -> S-002 -> S-003 -> S-002 (a chain entering a cycle), plus S-004 -> S-003
        links = {"S-001": "S-002", "S-002": "S-003", "S-003": "S-002", "S-004": "S-003"}
        lines = [",".join(fields)] + [
            ",".join([*self.source_row(source_id=sid).values(), parent])
            for sid, parent in links.items()
        ]
        result = self.run_raw(claims, "\n".join(lines) + "\n")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("parent_source_id cycle"), 1, result.stdout)
        error = json.loads(result.stdout)["errors"][0]
        self.assertIn(error["source_id"], {"S-002", "S-003"})
        self.assertEqual(error["row"], {"S-002": 3, "S-003": 4}[error["source_id"]])

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can read mode-000 files")
    def test_check_files_reports_unreadable_copy(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            base = Path(temp_dir)
            (base / "sources").mkdir()
            (base / "sources" / "b.pdf").write_bytes(b"x")
            (base / "sources" / "b.pdf").chmod(0)
            try:
                (base / "sources" / "b.pdf").read_bytes()
                self.skipTest("file stays readable after chmod(0) on this platform")
            except PermissionError:
                pass
            claims = base / "claims.csv"
            sources = base / "sources.csv"
            with claims.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerow(self.approved_row())
            with sources.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=SOURCE_FIELDS)
                writer.writeheader()
                writer.writerow(self.source_row(stored_copy="sources/b.pdf"))
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(claims), "--sources", str(sources),
                 "--check-files", "--json"],
                check=False, capture_output=True, text=True,
            )
            (base / "sources" / "b.pdf").chmod(0o600)
        self.assertEqual(result.returncode, 1, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("unreadable", json.dumps(payload))

    def test_check_files_rehashes_stored_copies(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            base = Path(temp_dir)
            (base / "sources").mkdir()
            (base / "sources" / "a.pdf").write_bytes(b"original bytes")
            import hashlib
            good = hashlib.sha256(b"original bytes").hexdigest()
            for sha, expect_ok in ((good, True), ("0" * 64, False)):
                claims = base / "claims.csv"
                sources = base / "sources.csv"
                with claims.open("w", newline="", encoding="utf-8") as handle:
                    writer = csv.DictWriter(handle, fieldnames=FIELDS)
                    writer.writeheader()
                    writer.writerow(self.approved_row())
                with sources.open("w", newline="", encoding="utf-8") as handle:
                    writer = csv.DictWriter(handle, fieldnames=SOURCE_FIELDS)
                    writer.writeheader()
                    writer.writerow(self.source_row(sha256=sha))
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), str(claims), "--sources", str(sources),
                     "--check-files", "--json"],
                    check=False, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode == 0, expect_ok, result.stdout)
            (base / "sources" / "a.pdf").unlink()
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(claims), "--sources", str(sources),
                 "--check-files", "--json"],
                check=False, capture_output=True, text=True,
            )
            self.assertIn("stored_copy not found", result.stdout)


if __name__ == "__main__":
    unittest.main()
