#!/usr/bin/env python3
"""Validate investigative claim and source ledgers before human publication review.

This is a completeness and consistency check on ledger metadata. It cannot tell
whether a claim is true, and reviewer names and timestamps are self-reported.
With --check-files it also reopens each retained copy and recomputes its SHA-256.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import datetime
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
ISO_OFFSET = re.compile(r"(Z|[+-]([01]\d|2[0-3])(:?[0-5]\d)?)$")
HOUR_OFFSET = re.compile(r"([+-]\d\d)$")
COMPACT_OFFSET = re.compile(r"([+-]\d\d)(\d\d)$")
# Evidence fields a blocked row may leave empty, provided `notes` says why.
BLOCKED_MAY_OMIT = {"source_locator", "source_excerpt_or_value", "transformation"}


def is_iso8601(value: str) -> bool:
    if "T" not in value:
        if len(value) != 10:
            return False
    else:
        time_part = value.split("T", 1)[1]
        if ("+" in time_part or "-" in time_part or time_part.endswith("Z")) and not ISO_OFFSET.search(time_part):
            return False
    normalized = value.replace("Z", "+00:00")
    if "T" in normalized:
        # Older Pythons only accept +HH:MM: turn +01 and +0130 into that form.
        normalized = COMPACT_OFFSET.sub(r"\1:\2", normalized)
        normalized = HOUR_OFFSET.sub(r"\1:00", normalized)
    try:
        datetime.fromisoformat(normalized)
    except ValueError:
        return False
    return True


def read_csv(path: Path, required_fields: set[str]) -> tuple[list[dict[str, str]], list[str]]:
    errors: list[str] = []
    number = 1
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader, None)
            if header is None:
                return [], [f"{path}: file is empty"]
            header = [name.strip() for name in header]
            duplicates = sorted({name for name in header if header.count(name) > 1})
            if duplicates:
                errors.append(f"{path}: duplicate columns: {', '.join(duplicates)}")
            missing = sorted(required_fields - set(header))
            if missing:
                errors.append(f"{path}: missing columns: {', '.join(missing)}")
            rows = []
            while True:
                number = reader.line_num + 1  # file line where this record starts
                cells = next(reader, None)
                if cells is None:
                    break
                if not any(cell.strip() for cell in cells):
                    continue
                if len(cells) != len(header):
                    errors.append(
                        f"{path}: row {number} has {len(cells)} cells, header has {len(header)}"
                    )
                    continue
                row = {key: value.strip() for key, value in zip(header, cells) if key}
                row["_line"] = str(number)
                rows.append(row)
            return rows, errors
    except UnicodeDecodeError as exc:
        return [], [f"{path}: not valid UTF-8 ({exc.reason} at byte {exc.start})"]
    except csv.Error as exc:
        return [], [f"{path}: CSV error in the record starting at line {number}: {exc}"]
    except OSError as exc:
        return [], [f"{path}: {exc}"]


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_sources(
    rows: list[dict[str, str]], check_files_in: Path | None = None
) -> tuple[dict[str, dict[str, str]], list[dict]]:
    sources: dict[str, dict[str, str]] = {}
    errors: list[dict] = []
    for row in rows:
        number = int(row.get("_line", 0))
        source_id = row.get("source_id", "")
        problems: list[str] = []
        required = [
            "source_id", "title", "source_type", "publisher_or_custodian",
            "original_location", "source_status",
        ]
        if row.get("source_status") != "missing":
            required.extend(("retrieved_at", "sha256", "stored_copy"))
        missing = [field for field in required if not row.get(field)]
        if source_id in sources:
            problems.append(f"duplicate source_id {source_id}")
        if row.get("source_status") not in SOURCE_STATUSES:
            problems.append(f"unknown source_status {row.get('source_status', '')!r}")
        if row.get("sha256") and not SHA256.fullmatch(row["sha256"]):
            problems.append("sha256 must be 64 hexadecimal characters")
        if row.get("retrieved_at") and not is_iso8601(row["retrieved_at"]):
            problems.append("retrieved_at must be an ISO-8601 date or time")
        if (
            check_files_in is not None
            and row.get("source_status") != "missing"
            and row.get("stored_copy")
        ):
            stored = check_files_in / row["stored_copy"]
            try:
                if not stored.is_file():
                    problems.append(f"stored_copy not found: {stored}")
                elif SHA256.fullmatch(row.get("sha256", "")) and file_sha256(stored) != row["sha256"].lower():
                    problems.append("sha256 does not match the stored copy")
            except OSError as exc:
                problems.append(f"stored_copy unreadable: {stored} ({exc.strerror or exc})")
        if missing or problems:
            errors.append({
                "ledger": "sources", "row": number, "source_id": source_id,
                "missing": missing, "problems": problems,
            })
        if source_id and source_id not in sources:
            sources[source_id] = row

    checked: set[str] = set()  # sources whose ancestry has already been walked
    reported_cycles: set[frozenset[str]] = set()
    for source_id, row in sources.items():
        parent = row.get("parent_source_id", "")
        problem = ""
        cycle: list[str] = []
        if parent and parent not in sources:
            problem = f"unknown parent_source_id {parent!r}"
        elif parent:
            chain = [source_id]
            on_path = {source_id}
            current = parent
            while current and current not in checked:
                if current in on_path:
                    cycle = chain[chain.index(current):]
                    if frozenset(cycle) not in reported_cycles:
                        reported_cycles.add(frozenset(cycle))
                        problem = "parent_source_id cycle: " + " -> ".join([*cycle, current])
                    break
                chain.append(current)
                on_path.add(current)
                current = sources.get(current, {}).get("parent_source_id", "")
            checked.update(on_path)
        if problem:
            # For a cycle, point at a source that's actually in the loop.
            culprit = cycle[0] if problem.startswith("parent_source_id cycle") else source_id
            errors.append({
                "ledger": "sources", "row": int(sources[culprit]["_line"]), "source_id": culprit,
                "missing": [], "problems": [problem],
            })
    return sources, errors


def validate_claims(rows: list[dict[str, str]], sources: dict[str, dict[str, str]]) -> list[dict]:
    errors: list[dict] = []
    if not rows:
        return [{"ledger": "claims", "row": 0, "claim_id": "", "evidence_id": "",
                 "missing": [], "problems": ["claim ledger has no rows"]}]
    evidence_ids: set[str] = set()
    claim_shapes: dict[str, tuple[str, str, str]] = {}
    for row in rows:
        number = int(row.get("_line", 0))
        claim_id = row.get("claim_id", "")
        evidence_id = row.get("evidence_id", "")
        problems: list[str] = []
        required = [
            "claim_id", "evidence_id", "claim_text", "claim_type",
            "publication_status", "source_id", "source_locator",
            "source_excerpt_or_value", "transformation", "review_status",
        ]
        if row.get("publication_status") == "blocked" and row.get("notes"):
            required = [field for field in required if field not in BLOCKED_MAY_OMIT]
        missing = [field for field in required if not row.get(field)]
        if evidence_id in evidence_ids:
            problems.append(f"duplicate evidence_id {evidence_id}")
        evidence_ids.add(evidence_id)
        if row.get("claim_type") not in CLAIM_TYPES:
            problems.append(f"unknown claim_type {row.get('claim_type', '')!r}")
        if row.get("publication_status") not in PUBLICATION_STATUSES:
            problems.append(f"unknown publication_status {row.get('publication_status', '')!r}")
        if row.get("review_status") not in REVIEW_STATUSES:
            problems.append(f"unknown review_status {row.get('review_status', '')!r}")
        if row.get("reviewed_at") and not is_iso8601(row["reviewed_at"]):
            problems.append("reviewed_at must be an ISO-8601 date or time")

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

        if row.get("review_status") == "approved" and (
            not row.get("reviewer") or not row.get("reviewed_at")
        ):
            problems.append("approved review requires reviewer and reviewed_at")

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
    parser.add_argument(
        "--check-files", nargs="?", const="", metavar="DIR",
        help="Reopen each stored_copy (relative to DIR, default: the source ledger's "
             "folder) and check that it exists and its SHA-256 matches",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of text")
    args = parser.parse_args()

    check_dir = None
    if args.check_files is not None:
        check_dir = Path(args.check_files) if args.check_files else args.sources.parent

    source_rows, source_file_errors = read_csv(args.sources, SOURCE_FIELDS)
    claim_rows, claim_file_errors = read_csv(args.claims, CLAIM_FIELDS)
    sources, row_errors = validate_sources(source_rows, check_dir)
    errors: list = [*source_file_errors, *claim_file_errors, *row_errors]
    if not source_file_errors and not claim_file_errors:
        errors.extend(validate_claims(claim_rows, sources))

    payload = {
        "status": "valid" if not errors else "invalid",
        "claim_rows": len(claim_rows),
        "source_rows": len(source_rows),
        "files_checked": check_dir is not None,
        "errors": errors,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    elif errors:
        print(f"INVALID: {len(errors)} issue(s)")
        for error in errors:
            print(json.dumps(error, sort_keys=True))
    else:
        checked = ", stored copies re-hashed" if check_dir is not None else ""
        print(f"VALID: {len(claim_rows)} evidence row(s), {len(source_rows)} source(s){checked}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
