# SPDX-License-Identifier: Apache-2.0
"""Chapter 12 solutions: Q2 (derive, don't drop: unregistered means riskiest), Q3 (allow-list and tripwire), Q4
(dropping a decision field needs evaluation evidence), Q5 (unknown provider terms are read as the worst case)."""
from __future__ import annotations

from aidlc import minimise

REGISTER = {"AST-100": {"tier": "critical"}, "AST-200": {"tier": "high"}, "AST-300": {"tier": "low"}}


def q2_derive() -> dict:
    out = {}
    for asset in ("AST-100", "AST-300", "AST-999"):
        p = minimise.derive({"cve_id": "CVE-2099-0001", "cvss": 9.8, "asset_id": asset}, REGISTER)
        out[asset] = p["asset_tier"]
    return out


def q3_outbound() -> dict:
    ok = minimise.derive({"cve_id": "CVE-2099-0001", "cvss": 9.8, "asset_id": "AST-100",
                          "description": "Heap overflow in parser."}, REGISTER)
    results = {"clean": "sent"}
    minimise.outbound(ok)
    for name, payload in {"extra_field": {**ok, "hostname": "pay-core-01"},
                          "hostname_in_text": {**ok, "description": "see pay-core-01.corp.internal"},
                          "aws_key_in_text": {**ok, "description": "key AKIAXXXXXXXXXXXXXXXX"}}.items():
        try:
            minimise.outbound(payload)
            results[name] = "sent"
        except minimise.Blocked:
            results[name] = "blocked"
    return results


# A tiny synthetic golden set: (cvss, asset tier, correct priority).
GOLDEN = [(9.8, "critical", "P1"), (9.1, "critical", "P1"), (9.3, "critical", "P1"), (9.0, "critical", "P1"),
          (9.6, "low", "P4"), (9.9, "high", "P2"), (7.5, "critical", "P2"), (5.0, "low", "P4"),
          (9.7, "critical", "P1"), (9.2, "critical", "P1")]


def _mock_model(cvss: float, tier: str | None) -> str:
    """Stands in for a model: uses the tier when it has it; without it, only very high scores look urgent."""
    if tier is None:
        return "P1" if cvss >= 9.5 else "P4"
    if tier == "critical" and cvss >= 9.0:
        return "P1"
    if (tier == "critical" and cvss >= 7.0) or (tier == "high" and cvss >= 9.0):
        return "P2"
    return "P4"


def q4_drop_vs_derive() -> dict:
    """P1 recall per treatment of the asset field. 'raw' sends the hostname (the model infers the tier),
    'drop' removes it, 'derive' sends asset_tier from the register."""
    p1 = [g for g in GOLDEN if g[2] == "P1"]
    recall = lambda mode: sum(_mock_model(c, None if mode == "drop" else t) == "P1" for c, t, _ in p1) / len(p1)
    return {mode: round(recall(mode), 2) for mode in ("raw", "drop", "derive")}


def q5_provider_screen(terms: dict) -> list[str]:
    """terms: trains_on_inputs (True/False/None), retention_days (int/None), region (str/None).
    Unknown answers are read as the worst case."""
    findings = []
    if terms.get("trains_on_inputs") is not False:
        findings.append("treated as training on inputs: get the contract clause")
    if not isinstance(terms.get("retention_days"), int):
        findings.append("retention unknown: blocking")
    if not terms.get("region"):
        findings.append("processing region unknown: check against the residency ADR")
    return findings
