# SPDX-License-Identifier: Apache-2.0
"""Chapter 27: continuous improvement. Change triggers decide what must be re-run (a model upgrade is a release);
the population stability index flags input drift; reviews have due dates; decommissioning revokes and purges."""
from __future__ import annotations

import math

TRIGGERS = {
    "model_version": ["p6.tep_decision", "p7.red_team_report", "p8.release_profile"],
    "prompt_version": ["p6.tep_decision", "p8.release_profile"],
    "new_tool": ["p1.intake", "p3.identity_grants", "p7.threat_model", "p8.release_profile"],
    "new_data_store": ["p2.screen", "p4.data_inventory"],
    "guardrail_change": ["p5.guardrail_register", "p6.tep_decision"],
}


def rerun_required(changes: list[str]) -> list[str]:
    unknown = [c for c in changes if c not in TRIGGERS]
    if unknown:                                        # an unclassified change re-runs everything
        return sorted({a for v in TRIGGERS.values() for a in v})
    return sorted({a for c in changes for a in TRIGGERS[c]})


def psi(expected: dict, actual: dict, eps: float = 1e-4) -> float:
    keys = set(expected) | set(actual)
    te, ta = sum(expected.values()) or 1, sum(actual.values()) or 1
    out = 0.0
    for k in keys:
        e, a = max(expected.get(k, 0) / te, eps), max(actual.get(k, 0) / ta, eps)
        out += (a - e) * math.log(a / e)
    return round(out, 4)


def drift_level(value: float) -> str:
    return "stable" if value < 0.1 else ("watch" if value < 0.25 else "investigate")


def overdue_reviews(schedule: dict, today: int) -> list[str]:
    return sorted(k for k, due in schedule.items() if due < today)


DECOMMISSION = ["disable entry point", "revoke credentials and grants", "remove from tool manifests and MCP pins",
                "purge stores per P4 (residual check empty)", "archive audit and evidence", "update AI register"]
