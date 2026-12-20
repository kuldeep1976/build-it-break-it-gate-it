# SPDX-License-Identifier: Apache-2.0
"""Chapter 19 solutions: Q1 (tamper and replay), Q2 (a valid developer signature is still not evidence), Q5 (the
metric is never read on bad evidence)."""
from __future__ import annotations

import json

from aidlc import evidence

KEY, PLAN, COMMIT = b"lab-only-key", "plan-sha-v2", "abc123"
REPORT = json.dumps({"p1_recall_lb": 0.91, "severe_misses": 0}).encode()


def q1_tamper_and_replay() -> dict:
    att = evidence.attest(KEY, "ci-evaluator", REPORT, PLAN, COMMIT, "run-17")
    tampered = REPORT.replace(b"0.91", b"0.99")
    used = {"run-17"}
    return {"tampered": evidence.verify(att, KEY, tampered, PLAN, COMMIT, set()),
            "replayed": evidence.verify(att, KEY, REPORT, PLAN, COMMIT, used)}


def q2_developer_signed() -> list[str]:
    att = evidence.attest(KEY, "developer", REPORT, PLAN, COMMIT, "run-18")
    return evidence.verify(att, KEY, REPORT, PLAN, COMMIT, set())


def q5_metric_not_read() -> dict:
    reads = []
    reader = lambda m: reads.append(m) or m["severe_misses"] == 0 and m["p1_recall_lb"] >= 0.90
    att = evidence.attest(KEY, "ci-evaluator", REPORT, PLAN, "other-commit", "run-19")
    bad = evidence.decide(att, KEY, REPORT, PLAN, COMMIT, set(), reader)
    reads_after_bad = len(reads)
    att2 = evidence.attest(KEY, "ci-evaluator", REPORT, PLAN, COMMIT, "run-20")
    good = evidence.decide(att2, KEY, REPORT, PLAN, COMMIT, set(), reader)
    return {"bad": bad, "reads_after_bad": reads_after_bad, "good": good["outcome"]}
