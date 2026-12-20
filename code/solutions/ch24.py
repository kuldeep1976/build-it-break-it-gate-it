# SPDX-License-Identifier: Apache-2.0
"""Chapter 24 solutions: silent failures and the monitor's response. A floor that stops firing, an agent that stops,
a monitor that dies, an unhandled finding; and automation that can only lower the mode."""
from __future__ import annotations

from aidlc import ops

HEALTHY = {"findings_in_system_of_record": [f"F{i}" for i in range(100)], "handled_ids": [f"F{i}" for i in range(100)],
           "escalations": 6, "last_heartbeat_age_min": 2, "monitor_last_seen_age_min": 3, "band": (0.02, 0.15)}


def q1_silent_failures() -> dict:
    cases = {"healthy": HEALTHY,
             "floor_stopped_firing": {**HEALTHY, "escalations": 0},
             "agent_stopped": {**HEALTHY, "last_heartbeat_age_min": 90, "handled_ids": []},
             "monitor_dead": {**HEALTHY, "monitor_last_seen_age_min": 60},
             "one_finding_dropped": {**HEALTHY, "handled_ids": HEALTHY["handled_ids"][:-1]}}
    return {k: ops.evaluate(v)["mode"] for k, v in cases.items()}


def q3_only_lowers() -> list[str]:
    return [ops.lower("manual", "full"), ops.lower("recommend_only", "full"), ops.lower("full", "manual")]


def q4_canary_catch_bound(caught: int, planted: int) -> float:
    """Lower bound on a reviewer's catch rate from known-answer canaries (Chapter 18)."""
    from aidlc.stats import cp_lower
    return round(cp_lower(caught, planted), 3)
