#!/usr/bin/env python3
"""Validate investigative claim and source ledgers before human publication review."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path


CLAIM_FIELDS = {
    "claim_id", "evidence_id", "claim_text", "claim_type", "publication_status",
    "source_id", "source_locator", "source_excerpt_or_value", "transformation",
    "reviewer", "reviewed_at", "review_status", "notes",
}
SOURCE_FIELDS = {
    "source_id", "title", "source_type", "publisher_or_custodian",
    "original_location", "retrieved_at", "sha256", "stored_copy",
    "source_status", "notes",
}
CLAIM_TYPES = {"direct", "derived", "attributed", "characterization"}
PUBLICATION_STATUSES = {"draft", "publishable", "blocked", "withdrawn"}
REVIEW_STATUSES = {"pending", "approved", "rejected", "needs-work"}
SOURCE_STATUSES = {"verified-copy", "provisional", "missing", "superseded"}
SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")


def read_csv(path: Path, required_fields: set[str]) -> tuple[list[dict[str, str]], list[str]]:
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            headers = set(reader.fieldnames or [])
            errors = []
            missing = sorted(required_fields - headers)
            if missing:
                errors.append(f"{path}: missing columns: {', '.join(missing)}")
            rows = [
                {key: (value or "").strip() for key, value in row.items() if key}
                for row in reader
            ]
            return rows, errors
    except (OSError, csv.Error) as exc:
        return [], [f"{path}: {exc}"]


def validate_sources(rows: list[dict[str, str]]) -> tuple[dict[str, dict[str, str]], list[dict]]:
    sources: dict[str, dict[str, str]] = {}
    errors: list[dict] = []
    for number, row in enumerate(rows, start=2):
        source_id = row.get("source_id", "")
        problems: list[str] = []
        required = [
            "source_id", "title", "source_type", "publisher_or_custodian",
            "original_location", "source_status",
        ]
        if row.get("source_status") != "missing":
            required.extend(("retrieved_at", "sha256", "stored_copy"))
        missing = [
            field
            for field in required
            if not row.get(field)
        ]
        if source_id in sources:
            problems.append(f"duplicate source_id {source_id}")
        if row.get("source_status") not in SOURCE_STATUSES:
            problems.append(f"unknown source_status {row.get('source_status', '')!r}")
        if row.get("sha256") and not SHA256.fullmatch(row["sha256"]):
            problems.append("sha256 must be 64 hexadecimal characters")
        if missing or problems:
            errors.append({
                "ledger": "sources", "row": number, "source_id": source_id,
                "missing": missing, "problems": problems,
            })
        if source_id and source_id not in sources:
            sources[source_id] = row
    return sources, errors


def validate_claims(rows: list[dict[str, str]], sources: dict[str, dict[str, str]]) -> list[dict]:
    errors: list[dict] = []
    evidence_ids: set[str] = set()
    claim_shapes: dict[str, tuple[str, str, str]] = {}
    for number, row in enumerate(rows, start=2):
        claim_id = row.get("claim_id", "")
        evidence_id = row.get("evidence_id", "")
        problems: list[str] = []
        missing = [
            field
            for field in (
                "claim_id", "evidence_id", "claim_text", "claim_type",
                "publication_status", "source_id", "source_locator",
                "source_excerpt_or_value", "transformation", "review_status",
            )
            if not row.get(field)
        ]
        if evidence_id in evidence_ids:
            problems.append(f"duplicate evidence_id {evidence_id}")
        evidence_ids.add(evidence_id)
        if row.get("claim_type") not in CLAIM_TYPES:
            problems.append(f"unknown claim_type {row.get('claim_type', '')!r}")
        if row.get("publication_status") not in PUBLICATION_STATUSES:
            problems.append(f"unknown publication_status {row.get('publication_status', '')!r}")
        if row.get("review_status") not in REVIEW_STATUSES:
            problems.append(f"unknown review_status {row.get('review_status', '')!r}")

        source = sources.get(row.get("source_id", ""))
        if not source:
            problems.append(f"unknown source_id {row.get('source_id', '')!r}")

        shape = (
            row.get("claim_text", ""),
            row.get("claim_type", ""),
            row.get("publication_status", ""),
        )
        if claim_id in claim_shapes and claim_shapes[claim_id] != shape:
            problems.append("rows for the same claim_id must use identical claim fields")
        elif claim_id:
            claim_shapes[claim_id] = shape

        if row.get("publication_status") == "publishable":
            if (
                row.get("review_status") != "approved"
                or not row.get("reviewer")
                or not row.get("reviewed_at")
            ):
                problems.append("publishable claim requires recorded human approval")
            if source and source.get("source_status") != "verified-copy":
                problems.append("publishable claim requires a verified-copy source")

        if missing or problems:
            errors.append({
                "ledger": "claims", "row": number, "claim_id": claim_id,
                "evidence_id": evidence_id, "missing": missing, "problems": problems,
            })
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate source identity, claim lineage, and human approval fields."
    )
    parser.add_argument("claims", type=Path, help="Claim ledger CSV")
    parser.add_argument("--sources", required=True, type=Path, help="Source ledger CSV")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of text")
    args = parser.parse_args()

    source_rows, source_file_errors = read_csv(args.sources, SOURCE_FIELDS)
    claim_rows, claim_file_errors = read_csv(args.claims, CLAIM_FIELDS)
    sources, row_errors = validate_sources(source_rows)
    errors: list = [*source_file_errors, *claim_file_errors, *row_errors]
    if not source_file_errors and not claim_file_errors:
        errors.extend(validate_claims(claim_rows, sources))

    payload = {
        "status": "valid" if not errors else "invalid",
        "claim_rows": len(claim_rows),
        "source_rows": len(source_rows),
        "errors": errors,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    elif errors:
        print(f"INVALID: {len(errors)} issue(s)")
        for error in errors:
            print(json.dumps(error, sort_keys=True))
    else:
        print(f"VALID: {len(claim_rows)} evidence row(s), {len(source_rows)} source(s)")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
