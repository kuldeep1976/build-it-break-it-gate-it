# SPDX-License-Identifier: Apache-2.0
"""Chapter 11 solutions: Q1 (composition and a split design) and Q2 (unknown approval)."""
from __future__ import annotations

from aidlc import intake


def q1_hr_assistant_split() -> dict:
    """One agent with untrusted wiki input, personal data and email = Rule of Two broken (composition T2). Split:
    a reader (no email) and a notifier that sends only templated messages built from structured fields."""
    combined = intake.composition_tier(True, True, True)
    reader = intake.composition_tier(True, True, False)
    notifier = intake.composition_tier(False, True, True)        # sees no untrusted text, only structured fields
    return {"combined": combined, "reader": reader, "notifier": notifier}


def q2_unknown_approval() -> dict:
    typed = {"declared_tier": "T1", "people_impact": "none", "untrusted_input": False, "sensitive_data": True,
             "external_comms": False, "actions": []}
    return intake.assess(typed, [{"name": "create_case", "effect": "write", "approval": "unknown"}])
