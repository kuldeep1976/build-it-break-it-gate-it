# SPDX-License-Identifier: Apache-2.0
"""Chapter 3 solutions: release readiness as a composition of records. Q2 (a missing threat model), Q4 (a
conditional record that may never be risk-accepted), Q5 (a record bound to another commit), Q6 (declared T1, P1
computes T2: the stricter tier decides which records are required)."""
from __future__ import annotations

from aidlc import release


def _dossier(tier="T2", p1="T2", drop=(), override=None, commit="abc123"):
    recs = {a: {"system": "SYS-01A", "commit": "abc123", "status": "approved", "evidence": "attested"}
            for a in release.REQUIRED[max(tier, p1, key=["T1", "T2", "T3"].index)] if a not in drop}
    for k, v in (override or {}).items():
        recs[k] = {**recs[k], **v}
    return {"system": "SYS-01A", "commit": commit, "declared_tier": tier, "p1_tier": p1, "records": recs}


def q2_missing_threat_model() -> dict:
    return release.readiness(_dossier(drop=("p7.threat_model",)))


def q4_conditional_threat_model() -> dict:
    return release.readiness(_dossier(override={"p7.threat_model": {"status": "conditional"}}))


def q4_conditional_screen() -> dict:
    """The P2 screen may be risk-accepted (time-boxed, named non-owner), so this is CONDITIONAL_GO, not NO_GO."""
    return release.readiness(_dossier(override={"p2.screen": {"status": "conditional"}}))


def q5_stale_binding() -> dict:
    return release.readiness(_dossier(override={"p6.tep_decision": {"commit": "old999"}}))


def q6_declared_lower_than_computed() -> dict:
    """The team declared T1 and supplied only T1 records; P1 computed T2. The gate uses the stricter tier."""
    d = _dossier(tier="T1", p1="T1")
    d["p1_tier"] = "T2"
    return release.readiness(d)
