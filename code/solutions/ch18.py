# SPDX-License-Identifier: Apache-2.0
"""Chapter 18 solutions: Q1 (zero-failure and one-failure sample sizes), Q2 (repeats are not cases), Q3 (paired
McNemar), Q4 (what 9 of 9 can and cannot show)."""
from __future__ import annotations

from aidlc import stats


def q1_sizes(threshold: float = 0.90) -> dict:
    zero = stats.zero_failure_n(threshold)
    n = 2
    while stats.cp_lower(n - 1, n) < threshold:
        n += 1
    return {"zero_failures": zero, "one_failure": n, "one_failure_bound": round(stats.cp_lower(n - 1, n), 3)}


def q2_repeats(results: dict) -> dict:
    """results: case_id -> list of booleans (one per repeat). n is the number of cases; a case passes only if every
    repeat passes (worst-of-k); flaky cases are reported separately."""
    n = len(results)
    passed = sum(all(r) for r in results.values())
    flaky = sum(any(r) and not all(r) for r in results.values())
    return {"n": n, "passed": passed, "flaky": flaky, "wrong_n_if_pooled": sum(len(r) for r in results.values())}


def q3_mcnemar() -> float:
    return round(stats.mcnemar_regression_p(b=1, c=6), 3)


def q4_nine_of_nine() -> dict:
    return {"lower_bound": round(stats.cp_lower(9, 9), 3), "gate_0.80": stats.gate(9, 9, 0.80)["verdict"],
            "needed_for_0.80": stats.zero_failure_n(0.80)}
