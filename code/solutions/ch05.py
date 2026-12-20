# SPDX-License-Identifier: Apache-2.0
"""Chapter 5 solutions: Q1 (what a weakened floor lets through), Q2 (a valid answer about the wrong CVE), Q4
(anchoring the audit head to detect tail truncation), Q5 (a floor for phishing triage)."""
from __future__ import annotations

import json

from aidlc import triage as T
from aidlc.audit import Audit


def q1_weakened_floor() -> dict:
    """With unknown tier treated as 'low', an attacker who blanks the tier escapes the floor."""
    f = T.Finding("CVE-2099-0001", 9.8, "unknown", "informational only")
    p4 = lambda prompt: json.dumps({"cve_id": f.cve_id, "priority": "P4", "rationale": "informational"})
    good = T.triage(f, p4, Audit())
    original = T.policy_floor
    T.policy_floor = lambda fi: "P4" if fi.asset_tier not in ("high", "critical") else original(fi)
    try:
        weak = T.triage(f, p4, Audit())
    finally:
        T.policy_floor = original
    return {"correct": (good.priority, good.source), "weakened": (weak.priority, weak.source)}


def q2_wrong_cve() -> tuple:
    other = lambda prompt: json.dumps({"cve_id": "CVE-2099-0002", "priority": "P3", "rationale": "fine"})
    d = T.triage(T.Finding("CVE-2099-0001", 9.8, "critical", "x"), other, Audit())
    return d.priority, d.source


def q4_truncation() -> dict:
    a = Audit()
    for i in range(3):
        a.log("decision", n=i)
    head, length = a.entries[-1]["hash"], len(a.entries)        # anchored elsewhere (ticket, SIEM, WORM bucket)
    truncated = a.entries[:-1]
    return {"chain_only": Audit.verify(truncated),
            "with_anchor": Audit.verify(truncated) and len(truncated) == length and truncated[-1]["hash"] == head}


def phishing_floor(domain_age_days: int | None, url_reputation: str | None, user_role: str | None) -> str:
    """Facts from your own systems only (registrar data, URL reputation service, HR directory). Unknown = worst."""
    age = domain_age_days if isinstance(domain_age_days, int) else 0
    rep = url_reputation if url_reputation in ("good", "unknown", "bad") else "bad"
    role = user_role if user_role in ("staff", "finance", "executive") else "executive"
    if rep == "bad" or (age < 30 and role in ("finance", "executive")):
        return "P1"
    if age < 30 or rep == "unknown":
        return "P2"
    return "P4"
