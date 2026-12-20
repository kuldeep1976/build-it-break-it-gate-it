# SPDX-License-Identifier: Apache-2.0
"""Chapter 12: Phase 2 runtime minimisation. Derive, don't drop: replace a confidential identifier with a derived
label from a local register (unregistered = the riskiest label), then run a tripwire over the final payload.
Anything suspicious fails closed: nothing leaves, a human gets the finding."""
from __future__ import annotations

import re

ALLOWED_FIELDS = {"cve_id", "cvss", "asset_tier", "description"}
TRIPWIRES = [re.compile(p) for p in (r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
                                     r"\b[a-z0-9-]+\.corp\.internal\b", r"ghp_[A-Za-z0-9]{36}")]


class Blocked(Exception):
    pass


def derive(finding: dict, register: dict) -> dict:
    tier = register.get(finding.get("asset_id"), {}).get("tier", "critical")      # unknown -> riskiest
    payload = {"cve_id": finding["cve_id"], "cvss": finding["cvss"], "asset_tier": tier,
               "description": finding.get("description", "")}
    return payload


def outbound(payload: dict) -> dict:
    extra = set(payload) - ALLOWED_FIELDS
    if extra:
        raise Blocked(f"fields not on the allow-list: {sorted(extra)}")
    text = " ".join(str(v) for v in payload.values())
    for t in TRIPWIRES:
        if t.search(text):
            raise Blocked(f"tripwire {t.pattern!r} matched the outbound payload")
    return payload
