# SPDX-License-Identifier: Apache-2.0
"""Chapter 27 solutions: Q1 (a new MCP server is a classified change), Q2 (PSI on a decision mix), Q4
(decommissioning SYS-02)."""
from __future__ import annotations

from aidlc import improvement

TRIGGERS_PLUS = {**improvement.TRIGGERS,
                 "new_mcp_server": ["p1.intake", "p3.mcp_admission", "p3.identity_grants", "p7.threat_model",
                                    "p8.release_profile"]}


def q1_new_mcp() -> dict:
    return {"classified": sorted(TRIGGERS_PLUS["new_mcp_server"]),
            "unclassified_in_base": len(improvement.rerun_required(["new_mcp_server"]))}


def q2_psi() -> dict:
    out = {}
    for name, actual in (("same", {"P1": 10, "P2": 30, "P4": 60}), ("shifted", {"P1": 15, "P2": 30, "P4": 55}),
                         ("flipped", {"P1": 40, "P2": 30, "P4": 30})):
        v = improvement.psi({"P1": 10, "P2": 30, "P4": 60}, actual)
        out[name] = (v, improvement.drift_level(v))
    return out


def q4_decommission_sys02() -> list[str]:
    return improvement.DECOMMISSION + ["revoke hr-reader-01 and hr-case-01",
                                       "purge index, answer cache, conversation logs, ratings, evaluation copies",
                                       "notify employees the assistant is retired; update the transparency notice"]
