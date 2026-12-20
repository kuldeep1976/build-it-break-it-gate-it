# SPDX-License-Identifier: Apache-2.0
"""Chapter 26 solutions: the runbook refuses to skip steps, containment means manual mode, evidence is preserved
before changes, and notification clocks run from detection."""
from __future__ import annotations

from aidlc.audit import Audit
from aidlc.incident import Incident, preserve

DEADLINES_H = {"internal": 1, "regulator_example": 72}     # placeholders: real values are counsel's configuration


def run_incident() -> dict:
    a = Audit()
    a.log("decision", n=1); a.log("decision", n=2)
    inc = Incident("INC-7", detected_at=0.0, deadlines_h=DEADLINES_H)
    errors = []
    for step, kw in (("assessed", {}),
                     ("contained", {"kill_switch": True, "credentials_revoked": True, "mode": "recommend_only"})):
        try:
            inc.advance(step, 60.0, **kw)
        except RuntimeError as e:
            errors.append(str(e))
    inc.advance("contained", 300.0, kill_switch=True, credentials_revoked=True, mode="manual")
    inc.advance("evidence_preserved", 900.0, **preserve(a.entries))
    overdue_at_2h = inc.overdue(2 * 3600)
    inc.advance("assessed", 3 * 3600)
    inc.advance("notified", 4 * 3600, recipients=["dpo", "counsel"])
    return {"errors": errors, "overdue_at_2h": overdue_at_2h, "overdue_after_notice": inc.overdue(100 * 3600),
            "state": inc.state}
