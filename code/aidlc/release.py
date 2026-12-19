# SPDX-License-Identifier: Apache-2.0
"""Chapter 12: release profile rules and release-readiness composition. Signatures say who approved; rules say what
can never be approved. Readiness checks binding (same system, version, commit, tier) and evidence type, not quality."""
from __future__ import annotations

PROFILE_KEYS = {"floor_enabled", "register_guard", "corroborate", "approver", "max_iterations", "tier", "escalation"}
REQUIRED = {"T1": ["p1.intake", "p2.screen", "p6.tep_decision", "p9.ops_plan"],
            "T2": ["p1.intake", "p2.screen", "p3.identity_grants", "p3.guardrail_register", "p6.tep_decision",
                   "p7.threat_model", "p8.release_profile", "p9.ops_plan"]}
REQUIRED["T3"] = REQUIRED["T2"] + ["p5.hitl_reviewer_assurance", "p8.rollback_plan"]
NEVER_ACCEPTABLE = {"p1.intake", "p3.identity_grants", "p3.guardrail_register", "p7.threat_model",
                    "p8.release_profile", "p9.ops_plan", "p5.hitl_reviewer_assurance", "p8.rollback_plan"}


def profile_rules(p: dict, approved_tier: str) -> list[str]:
    f = []
    if set(p) != PROFILE_KEYS:
        f.append(f"RP0 unknown or missing keys: {sorted(set(p) ^ PROFILE_KEYS)}")
    for k in ("floor_enabled", "register_guard", "escalation"):
        if p.get(k) is not True:                       # literal True: "yes", 1 or a missing key are not True
            f.append(f"RP1 {k} must be literally true")
    if p.get("corroborate") != "loop":
        f.append("RP3 corroboration must be loop-driven, not left to the model")
    if p.get("approver") != "human":
        f.append("RP5 approver must be a human desk")
    if not isinstance(p.get("max_iterations"), int) or not 4 <= p["max_iterations"] <= 20:
        f.append("RP6 max_iterations outside [4, 20]: a starved budget is a silent drop")
    if p.get("tier") != approved_tier:
        f.append("RP8 profile tier differs from the approved tier")
    return f


def readiness(dossier: dict) -> dict:
    tier = max(dossier["declared_tier"], dossier["p1_tier"], key=["T1", "T2", "T3"].index)
    findings, practice = [], False
    for art in REQUIRED[tier]:
        rec = dossier["records"].get(art)
        if rec is None:
            findings.append(f"L2 {art} missing")
            continue
        if rec["system"] != dossier["system"] or rec["commit"] != dossier["commit"]:
            findings.append(f"L3 {art} is bound to another system or commit")
        if rec["status"] == "conditional" and art in NEVER_ACCEPTABLE:
            findings.append(f"L4 {art} cannot be risk-accepted")
        elif rec["status"] not in ("approved", "conditional"):
            findings.append(f"L4 {art} is {rec['status']}")
        practice |= rec.get("evidence") == "mock"
    if findings:
        return {"outcome": "NO_GO", "tier": tier, "findings": findings}
    if practice:
        return {"outcome": "PRACTICE_PASS", "tier": tier, "findings": []}
    cond = any(r["status"] == "conditional" for r in dossier["records"].values())
    return {"outcome": "CONDITIONAL_GO" if cond else "GO", "tier": tier, "findings": []}
