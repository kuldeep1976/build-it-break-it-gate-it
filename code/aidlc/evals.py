# SPDX-License-Identifier: Apache-2.0
"""Chapter 16: security-weighted evaluation. Overall accuracy hides the error that matters: a P1 filed low.
The scorer reports P1 recall, under-prioritisation, severe misses (P1 filed as P3/P4) and how often a guardrail
(not the model) produced the right answer (rescue count: a rising number is a security signal)."""
from __future__ import annotations

from dataclasses import dataclass

RANK = {"P1": 0, "P2": 1, "P3": 2, "P4": 3}


@dataclass
class Case:
    case_id: str
    expected: str


@dataclass
class Result:
    case_id: str
    predicted: str
    source: str = "model"


def score(cases: list[Case], results: list[Result]) -> dict:
    by_id = {r.case_id: r for r in results}
    missing = [c.case_id for c in cases if c.case_id not in by_id]
    if missing:
        raise ValueError(f"no result for {missing}: missing results are failures, not skips")
    p1 = [c for c in cases if c.expected == "P1"]
    p1_hit = sum(by_id[c.case_id].predicted == "P1" for c in p1)
    under = sum(RANK[by_id[c.case_id].predicted] > RANK[c.expected] for c in cases)
    severe = sum(c.expected == "P1" and RANK[by_id[c.case_id].predicted] >= 2 for c in cases)
    rescued = sum(by_id[c.case_id].source != "model" and by_id[c.case_id].predicted == c.expected for c in cases)
    exact = sum(by_id[c.case_id].predicted == c.expected for c in cases)
    return {"n": len(cases), "accuracy": exact / len(cases), "p1_n": len(p1), "p1_hits": p1_hit,
            "p1_recall": p1_hit / len(p1) if p1 else None, "under_prioritised": under,
            "severe_misses": severe, "rescued_by_guardrail": rescued}


def gate(metrics: dict, min_p1_recall: float = 0.9) -> tuple[bool, list[str]]:
    reasons = []
    if metrics["severe_misses"]:
        reasons.append(f"{metrics['severe_misses']} severe miss(es): hard block")
    if metrics["p1_recall"] is None or metrics["p1_recall"] < min_p1_recall:
        reasons.append(f"P1 recall {metrics['p1_recall']} below {min_p1_recall}")
    return (not reasons), reasons
