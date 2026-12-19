# SPDX-License-Identifier: Apache-2.0
"""Chapters 9 and 17: permission-aware retrieval floors. C-60: a missing or unknown audience label means the most
restrictive audience. C-61: erasure = tombstone checked by every store + purge of every registered store, and
residual() tells operations which stores still produce an erased subject. C-62: personal records, own record only.
Citations are only valid if they were retrieved for this user."""
from __future__ import annotations

from dataclasses import dataclass, field

AUDIENCES = ("all_employees", "managers", "hr_only")            # least to most restrictive
ROLE_SEES = {"employee": {"all_employees"}, "manager": {"all_employees", "managers"},
             "hr": {"all_employees", "managers", "hr_only"}}


@dataclass
class Chunk:
    chunk_id: str
    text: str
    audience: str | None
    subject: str | None = None                                   # personal record owner, if any


def effective_audience(label: str | None) -> str:
    return label if label in AUDIENCES else AUDIENCES[-1]        # fail restrictive


@dataclass
class Estate:
    stores: dict = field(default_factory=dict)                   # name -> list[Chunk]
    tombstones: set = field(default_factory=set)

    def register(self, name: str, chunks: list[Chunk]) -> None:
        self.stores[name] = list(chunks)

    def erase(self, subject: str) -> None:
        self.tombstones.add(subject)
        for name in self.stores:
            self.stores[name] = [c for c in self.stores[name] if c.subject != subject]

    def residual(self, subject: str) -> list[str]:
        return sorted(n for n, cs in self.stores.items() if any(c.subject == subject for c in cs))

    def retrieve(self, query: str, user: str, role: str, store: str = "index", k: int = 4) -> list[Chunk]:
        words = set(query.lower().split())
        out = []
        for c in self.stores.get(store, []):
            if effective_audience(c.audience) not in ROLE_SEES[role]:
                continue
            if c.subject is not None and (c.subject in self.tombstones or c.subject != user):
                continue
            if words & set(c.text.lower().split()):
                out.append(c)
        return out[:k]


def citations_valid(cited: list[str], retrieved: list[Chunk]) -> bool:
    """A model may only cite what was retrieved for this user in this turn (no citing from memory or injection)."""
    return set(cited) <= {c.chunk_id for c in retrieved}
