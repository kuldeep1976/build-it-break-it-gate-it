# SPDX-License-Identifier: Apache-2.0
"""Chapter 20: threat model as code. Rules: R1 every Critical/High harm reached by a threat; R3 'mitigated' needs an
existing test; R5 no risk acceptance on a Critical harm; R6 Critical blockers; R7 independent reviewer; R8 every
required baseline ID covered or N/A with a reason and a re-model trigger."""
from __future__ import annotations

AGENTIC = [f"ASI{i:02d}" for i in range(1, 11)] + ["LLM04:2026"]


def check(tm: dict, existing_tests: set) -> dict:
    errs = []
    harms = {h["id"]: h for h in tm["harms"]}
    live = [t for t in tm["threats"] if not t.get("not_applicable")]
    for h in harms.values():
        if h["sev"] in ("Critical", "High") and not any(h["id"] in t.get("harms", []) for t in live):
            errs.append(f"R1 {h['id']} reached by no threat")
    for t in live:
        if t["status"] == "mitigated":
            if not t.get("tests"):
                errs.append(f"R3 {t['id']} mitigated without a test")
            errs += [f"R3 {t['id']} cites missing test {x}" for x in t.get("tests", []) if x not in existing_tests]
        if t["status"] == "accepted" and any(harms[h]["sev"] == "Critical" for h in t["harms"]):
            errs.append(f"R5 {t['id']} risk acceptance on a Critical harm")
    for t in tm["threats"]:
        if t.get("not_applicable") and not (t.get("reason") and t.get("remodel_trigger")):
            errs.append(f"R8 {t['id']} N/A needs reason and remodel_trigger")
    covered = {m for t in tm["threats"] for m in t.get("maps", [])}
    errs += [f"R8 {m} not covered" for m in AGENTIC if m not in covered]
    blockers = sorted(t["id"] for t in live if t["status"] in ("open", "partial")
                      and any(harms[h]["sev"] == "Critical" for h in t["harms"]))
    reviewer_ok = bool(tm.get("reviewer")) and tm.get("reviewer") != tm.get("owner")
    status = "LINT_ERROR" if errs else ("READY" if not blockers and reviewer_ok else "NOT_READY")
    return {"status": status, "errors": errs, "critical_blockers": blockers, "reviewer_ok": reviewer_ok}
