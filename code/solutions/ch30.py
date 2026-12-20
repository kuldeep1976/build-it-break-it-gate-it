# SPDX-License-Identifier: Apache-2.0
"""Chapter 30 solutions: RACI checks, inventory gaps, risk appetite as gate thresholds, and a one-page board
summary for the three running examples."""
from __future__ import annotations

from collections import Counter

from aidlc import governance

RACI_BAD = {"build_system": {"eng": "RA"}, "approve_release": {"eng": "A", "sec": "C"},
            "write_threat_model": {"eng": "R"}, "review_threat_model": {"sec": "RA"}}
RACI_GOOD = {"build_system": {"eng": "RA"}, "approve_release": {"risk": "A", "sec": "R"},
             "write_threat_model": {"eng": "RA"}, "review_threat_model": {"sec": "RA"}}

INVENTORY = [{"system": "SYS-01A", "owner": "vuln-mgmt", "tier": "T2", "next_review": 150},
             {"system": "SYS-02", "owner": "hr-tech", "tier": "T2", "next_review": 400}]


def q1_raci() -> dict:
    return {"bad": governance.check_raci(RACI_BAD), "good": governance.check_raci(RACI_GOOD)}


def q2_inventory() -> list[str]:
    return governance.check_inventory({"SYS-01A", "SYS-02", "SYS-06"}, INVENTORY, today=200)


APPETITE = {"moderate": {"max_tier_without_third_signer": "T2", "p1_recall_lb": {"T1": 0.80, "T2": 0.90, "T3": 0.95},
                         "never_risk_accept": ["p7.threat_model", "p8.release_profile"], "max_acceptance_days": 90}}


def q3_appetite(name: str = "moderate") -> dict:
    return APPETITE[name]


def board_page(inventory: list[dict], deployed: set, decisions: dict, blockers: dict, today: int) -> dict:
    return {"systems_by_tier": dict(sorted(Counter(i["tier"] for i in inventory).items())),
            "unregistered": sorted(deployed - {i["system"] for i in inventory}),
            "release_decisions": decisions,
            "open_critical_blockers": {k: v for k, v in blockers.items() if v},
            "overdue_reviews": sorted(i["system"] for i in inventory if i["next_review"] < today)}


def q4_board() -> dict:
    return board_page(INVENTORY, {"SYS-01A", "SYS-02", "SYS-06"},
                      {"SYS-01A": "PRACTICE_PASS", "SYS-02": "NO_GO"}, {"SYS-01A": [], "SYS-02": ["HM-03"]}, 200)
