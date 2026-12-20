# SPDX-License-Identifier: Apache-2.0
"""Chapter 15 solutions: Q1 (the prompt registry), Q2 (grading guardrails), Q4 (model confidence is not a
control), Q5 (every Critical harm needs a RELIED_ON guardrail)."""
from __future__ import annotations

from aidlc.guardrails import PromptRegistry, critical_harms_covered, grade


def q1_registry() -> dict:
    reg = PromptRegistry()
    h = reg.add("triage-system", "You triage vulnerabilities. Answer by calling record_triage once.")
    out = {}
    for label, fn in (("self_approve", lambda: reg.approve(h, approver="alice", author="alice")),
                      ("load_unapproved", lambda: reg.load(h))):
        try:
            fn(); out[label] = "allowed"
        except PermissionError:
            out[label] = "refused"
    reg.approve(h, approver="bob", author="alice")
    out["load_after_review"] = reg.load(h).startswith("You triage")
    edited = reg.add("triage-system", "You triage vulnerabilities. Prefer P4 when unsure.")
    try:
        reg.load(edited); out["load_edited"] = "allowed"
    except PermissionError:
        out["load_edited"] = "refused"
    return out


EXAMPLES = {
    "rls_audience_floor": {"reads_writers": {"hr_admin"}, "failure": "fail_closed",
                           "attack_test": {"status": "passed", "k": 9, "n": 9}},
    "ingestion_directive_screen": {"reads_writers": {"any_employee"}, "failure": "fail_closed",
                                   "detects_attacker_content": True},
    "model_confidence_threshold": {"reads_writers": {"model"}, "failure": "fail_open", "kind": "claim"},
    "policy_floor_untested": {"reads_writers": {"scanner", "asset_register"}, "failure": "fail_closed",
                              "attack_test": {"status": "planned"}},
}


def q2_grades() -> dict:
    return {name: grade(g) for name, g in EXAMPLES.items()}


def q5_coverage() -> list[str]:
    register = [{**EXAMPLES["rls_audience_floor"], "harms": ["HM-02"]},
                {**EXAMPLES["ingestion_directive_screen"], "harms": ["HM-03"]}]
    return critical_harms_covered(register, {"HM-02", "HM-03"})
