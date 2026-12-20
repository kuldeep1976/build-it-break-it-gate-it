# SPDX-License-Identifier: Apache-2.0
"""Chapter 22 solutions: Q1 (a validly signed profile that weakens a control), Q2 (a starved budget), Q4 (T3 needs
more records than T2)."""
from __future__ import annotations

from aidlc import release

GOOD = {"floor_enabled": True, "register_guard": True, "corroborate": "loop", "approver": "human",
        "max_iterations": 8, "tier": "T2", "escalation": True}


def q1_weakened_profiles() -> dict:
    return {"good": release.profile_rules(GOOD, "T2"),
            "floor_yes": release.profile_rules({**GOOD, "floor_enabled": "yes"}, "T2"),
            "model_corroborates": release.profile_rules({**GOOD, "corroborate": "model"}, "T2"),
            "extra_key": release.profile_rules({**GOOD, "debug_skip_floor": True}, "T2")}


def q2_budgets() -> dict:
    return {n: release.profile_rules({**GOOD, "max_iterations": n}, "T2") for n in (2, 8, 50)}


def q4_t3_extra() -> list[str]:
    return sorted(set(release.REQUIRED["T3"]) - set(release.REQUIRED["T2"]))


def q5_tier_mismatch() -> list[str]:
    return release.profile_rules({**GOOD, "tier": "T2"}, "T3")
