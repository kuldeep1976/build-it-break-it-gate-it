# SPDX-License-Identifier: Apache-2.0
"""Chapter 20 solutions: a minimal threat model that lints READY, and the ways to break it: a 'mitigated' threat
without a test (R3), an N/A without a trigger (R8), an open threat on a Critical harm (R6 blocker) and an owner
reviewing their own model (R7)."""
from __future__ import annotations

import copy

from aidlc import threat_model
from aidlc.threat_model import AGENTIC

TESTS = {"test_floor_blocks_p4", "test_send_email_never_offered"}


def base() -> dict:
    threats = [{"id": "T1", "harms": ["HM-01"], "status": "mitigated", "tests": ["test_floor_blocks_p4"],
                "maps": ["ASI01", "ASI09"]},
               {"id": "T2", "harms": ["HM-02"], "status": "mitigated", "tests": ["test_send_email_never_offered"],
                "maps": ["ASI02", "ASI03"]}]
    others = [m for m in AGENTIC if m not in {"ASI01", "ASI09", "ASI02", "ASI03"}]
    threats += [{"id": f"NA-{m}", "not_applicable": True, "reason": "no such component in this version",
                 "remodel_trigger": "exec" if m == "ASI05" else "multi_agent", "maps": [m]} for m in others]
    return {"owner": "alice", "reviewer": "bob",
            "harms": [{"id": "HM-01", "sev": "Critical"}, {"id": "HM-02", "sev": "Critical"}],
            "threats": threats}


def variants() -> dict:
    out = {"base": threat_model.check(base(), TESTS)}
    m = copy.deepcopy(base()); m["threats"][0]["tests"] = []
    out["no_test"] = threat_model.check(m, TESTS)
    m = copy.deepcopy(base()); m["threats"][0]["tests"] = ["test_that_does_not_exist"]
    out["missing_test"] = threat_model.check(m, TESTS)
    m = copy.deepcopy(base()); m["threats"][2].pop("remodel_trigger")
    out["na_without_trigger"] = threat_model.check(m, TESTS)
    m = copy.deepcopy(base()); m["threats"][1]["status"] = "partial"
    out["critical_blocker"] = threat_model.check(m, TESTS)
    m = copy.deepcopy(base()); m["reviewer"] = "alice"
    out["self_review"] = threat_model.check(m, TESTS)
    return {k: (v["status"], v["errors"][:1], v["critical_blockers"]) for k, v in out.items()}
