# SPDX-License-Identifier: Apache-2.0
"""Chapter 28: route intake flags to obligations that counsel must confirm. This is a routing table, not legal
advice: every entry names its source so it can be verified against the current text."""
from __future__ import annotations

ROUTES = {
    "eu_high_risk_candidate": [("EU AI Act Annex III / Art 6", "high-risk classification review by counsel")],
    "eu_transparency": [("EU AI Act Art 50", "transparency notice to people interacting with or exposed to the AI")],
    "personal_data_eu": [("GDPR Art 35", "DPIA where processing is likely high risk")],
    "personal_data_in": [("India DPDP Act 2023 + Rules 2025", "notice, consent or legitimate use, breach reporting")],
    "children_or_disability_in": [("DPDP Act s.9(1)", "verifiable consent of parent or lawful guardian")],
    "any_ai_system": [("ISO/IEC 42001", "within the AI management system scope: risk and impact assessment"),
                      ("NIST AI RMF 1.0", "map, measure and manage the system's risks")],
}


def obligations(flags: set) -> list[tuple]:
    out = list(ROUTES["any_ai_system"])
    for f in sorted(flags):
        if f not in ROUTES:
            out.append(("UNKNOWN FLAG", f"'{f}' has no route: send to counsel"))
        elif f != "any_ai_system":
            out += ROUTES[f]
    return out
