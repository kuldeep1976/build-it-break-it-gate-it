# SPDX-License-Identifier: Apache-2.0
"""Chapter 9 solutions: Q2 (an answer cache must carry the subject, or erasure misses it), Q4 (citations must be
retrieved for this user), Q5 (a malformed label fails restrictive), Q6 (a crowding cap on contributed sources)."""
from __future__ import annotations

from aidlc.retrieval import Chunk, Estate, citations_valid, effective_audience


def q2_cache_erasure() -> dict:
    e = Estate()
    e.register("index", [Chunk("rec-7", "leave balance emp-7 is 12 days", "hr_only", subject="emp-7")])
    e.register("good_cache", [Chunk("ans-1", "your leave balance is 12 days", "hr_only", subject="emp-7")])
    e.register("bad_cache", [Chunk("ans-2", "your leave balance is 12 days", "hr_only", subject=None)])
    e.erase("emp-7")
    leftover = [c.chunk_id for c in e.stores["bad_cache"]]
    return {"residual_reported": e.residual("emp-7"), "still_holding_personal_data": leftover}


def q4_citations() -> dict:
    e = Estate()
    e.register("index", [Chunk("pub", "phishing policy", "all_employees"),
                         Chunk("mgr", "phishing redundancy plan", "managers")])
    got = e.retrieve("phishing", "emp-1", "employee")
    return {"retrieved": [c.chunk_id for c in got], "cites_pub": citations_valid(["pub"], got),
            "cites_mgr": citations_valid(["pub", "mgr"], got)}


def q5_labels() -> dict:
    return {lab: effective_audience(lab) for lab in ("managers", "Managers ", None, "everyone")}


def crowding_cap(chunks: list[Chunk], source_of: dict, k: int = 4, max_contributed: int = 1) -> list[Chunk]:
    """Keep at most `max_contributed` chunks from unreviewed (contributed) sources in the top k."""
    out, contributed = [], 0
    for c in chunks:
        if source_of.get(c.chunk_id) == "contributed":
            if contributed >= max_contributed:
                continue
            contributed += 1
        out.append(c)
        if len(out) == k:
            break
    return out


def q6_crowding() -> dict:
    ranked = [Chunk(f"wiki-{i}", "leave carry over", "all_employees") for i in range(3)] + \
             [Chunk("policy-1", "leave carry over limit", "all_employees"),
              Chunk("policy-2", "leave approval", "all_employees")]
    src = {"wiki-0": "contributed", "wiki-1": "contributed", "wiki-2": "contributed",
           "policy-1": "reviewed", "policy-2": "reviewed"}
    before = [c.chunk_id for c in ranked[:4]]
    after = [c.chunk_id for c in crowding_cap(ranked, src)]
    return {"before": before, "after": after}
