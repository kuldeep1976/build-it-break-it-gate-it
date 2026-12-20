# SPDX-License-Identifier: Apache-2.0
"""Chapter 14 solutions: Q2 (a missing label hides the chunk), Q3 (a store registered after erasure is still
blocked by the tombstone, but must also be purged), Q4 (scanning 'synthetic' data), Q5 (copies never outlive
their source)."""
from __future__ import annotations

import re

from aidlc.retrieval import Chunk, Estate


def q2_missing_label() -> dict:
    e = Estate()
    e.register("index", [Chunk("c1", "redundancy plan for team b", None)])
    return {role: [c.chunk_id for c in e.retrieve("redundancy", "u", role)] for role in ("employee", "manager", "hr")}


def q3_late_store() -> dict:
    e = Estate()
    e.register("index", [Chunk("r7", "emp-7 leave 12 days", "hr_only", subject="emp-7")])
    e.erase("emp-7")
    e.register("restored_backup", [Chunk("r7", "emp-7 leave 12 days", "hr_only", subject="emp-7")])
    return {"retrievable_by_emp7": [c.chunk_id for c in e.retrieve("leave", "emp-7", "hr", store="restored_backup")],
            "residual": e.residual("emp-7")}


REAL_ID_PATTERNS = {"corporate_email": re.compile(r"\b[\w.]+@(?:corp\.example|example\.com)\b"),
                    "employee_id": re.compile(r"\bE\d{6}\b"),
                    "indian_mobile": re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")}


def q4_scan_synthetic(rows: list[str]) -> dict:
    """Count rows that look like real identifiers. Any hit means 'synthetic' is not proven."""
    hits = {name: sum(bool(rx.search(r)) for r in rows) for name, rx in REAL_ID_PATTERNS.items()}
    return {k: v for k, v in hits.items() if v}


def q5_copy_retention(stores: dict) -> list[str]:
    """stores: name -> {source: name | None, retention_days: int}. A copy may not be kept longer than its source."""
    return sorted(n for n, s in stores.items()
                  if s.get("source") and s["retention_days"] > stores[s["source"]]["retention_days"])
