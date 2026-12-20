# SPDX-License-Identifier: Apache-2.0
"""Chapter 18: statistics for security gates (stdlib only). Gate on the one-sided lower confidence bound, never on
the point estimate; size the critical slice from the threshold; compare model versions paired (exact McNemar)."""
from __future__ import annotations

import math


def _binom_cdf(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))


def cp_lower(k: int, n: int, alpha: float = 0.05) -> float:
    """One-sided Clopper-Pearson lower bound for k successes in n trials (bisection on the binomial tail)."""
    if not 0 <= k <= n or n == 0:
        raise ValueError("need 0 <= k <= n and n > 0")
    if k == 0:
        return 0.0
    if k == n:
        return alpha ** (1.0 / n)
    lo, hi = 0.0, k / n
    for _ in range(100):                       # find p where P(X >= k | p) = alpha
        mid = (lo + hi) / 2
        if 1 - _binom_cdf(k - 1, n, mid) < alpha:
            lo = mid
        else:
            hi = mid
    return lo


def zero_failure_n(threshold: float, alpha: float = 0.05) -> int:
    """Smallest n such that n/n successes gives a lower bound >= threshold: the minimum critical-slice size."""
    n = 1
    while alpha ** (1.0 / n) < threshold:
        n += 1
    return n


def mcnemar_regression_p(b: int, c: int) -> float:
    """b = cases that passed before and fail now, c = failed before and pass now. One-sided exact p for regression."""
    m = b + c
    if m == 0:
        return 1.0
    return sum(math.comb(m, i) for i in range(b, m + 1)) / 2 ** m


def gate(k: int, n: int, threshold: float, alpha: float = 0.05) -> dict:
    lb = cp_lower(k, n, alpha)
    verdict = "PASS" if lb >= threshold else ("INSUFFICIENT_EVIDENCE" if k / n >= threshold else "FAIL")
    return {"point": k / n, "lower_bound": round(lb, 4), "threshold": threshold, "verdict": verdict}
