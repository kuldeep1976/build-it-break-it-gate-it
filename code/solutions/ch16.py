# SPDX-License-Identifier: Apache-2.0
"""Chapter 16 solutions: Q1 (a severe miss blocks at 95% accuracy), Q2 (missing results are failures, not skips),
Q3 (raw versus system: a rising rescue count hides a degrading model), Q5 (hashing the golden set)."""
from __future__ import annotations

import hashlib
import json

from aidlc.evals import Case, Result, gate, score


def q1_severe_miss() -> dict:
    cases = [Case(f"c{i}", "P3") for i in range(19)] + [Case("p1", "P1")]
    results = [Result(f"c{i}", "P3") for i in range(19)] + [Result("p1", "P4")]
    m = score(cases, results)
    ok, reasons = gate(m)
    return {"accuracy": m["accuracy"], "passed": ok, "reasons": reasons}


def q2_skip_on_error() -> str:
    cases = [Case("a", "P1"), Case("b", "P1")]
    try:
        score(cases, [Result("a", "P1")])          # attacker made case b crash, e.g. with an oversized input
        return "scored"
    except ValueError as e:
        return f"raised: {e}"


def q3_raw_vs_system() -> dict:
    cases = [Case(f"p{i}", "P1") for i in range(10)]
    before_raw = [Result(f"p{i}", "P1") for i in range(9)] + [Result("p9", "P4")]
    after_raw = [Result(f"p{i}", "P1") for i in range(5)] + [Result(f"p{i}", "P4") for i in range(5, 10)]
    as_system = lambda raw: [Result(r.case_id, "P1", "model" if r.predicted == "P1" else "policy_floor") for r in raw]
    out = {}
    for name, raw in (("before", before_raw), ("after", after_raw)):
        s = score(cases, as_system(raw))
        out[name] = {"raw_p1_recall": score(cases, raw)["p1_recall"], "system_p1_recall": s["p1_recall"],
                     "rescued": s["rescued_by_guardrail"]}
    return out


def q5_dataset_hash(cases: list[dict]) -> str:
    """Canonical JSON, sorted by case ID, then SHA-256: the same set always gives the same hash."""
    canon = json.dumps(sorted(cases, key=lambda c: c["case_id"]), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canon.encode()).hexdigest()
