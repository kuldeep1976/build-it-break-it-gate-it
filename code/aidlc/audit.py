# SPDX-License-Identifier: Apache-2.0
"""Chapter 1: hash-chained audit log. Every entry commits to the previous one, so an edit or a deletion in the
middle breaks the chain. A chain cannot detect tail truncation on its own (Chapter 13 pairs it with a system of record)."""
from __future__ import annotations

import hashlib
import json


class Audit:
    def __init__(self) -> None:
        self.entries: list[dict] = []
        self._prev = "0" * 64

    def log(self, event: str, **fields) -> dict:
        body = {"seq": len(self.entries), "event": event, **fields, "prev": self._prev}
        digest = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
        entry = {**body, "hash": digest}
        self.entries.append(entry)
        self._prev = digest
        return entry

    @staticmethod
    def verify(entries: list[dict]) -> bool:
        prev = "0" * 64
        for e in entries:
            body = {k: v for k, v in e.items() if k != "hash"}
            if body.get("prev") != prev:
                return False
            prev = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
            if prev != e["hash"]:
                return False
        return True
