# SPDX-License-Identifier: Apache-2.0
"""Chapter 13 solutions: Q1 (scope laundering), Q3 (over- and under-grant are both findings), Q4 (splitting an
agent that breaks the Rule of Two), Q5 (identity must be platform-issued)."""
from __future__ import annotations

from aidlc import architecture

TOOLS = [{"name": "read_web", "kind": "read", "scope": "web:read", "untrusted": True},
         {"name": "read_crm", "kind": "read", "scope": "crm:read", "sensitive": True},
         {"name": "send_email", "kind": "external", "scope": "mail:send"}]


def q1_laundering() -> list[str]:
    plan = {"tools": [{"name": "update_ticket", "kind": "write", "scope": "ticket:read"}],
            "agents": [{"id": "a", "tools": ["update_ticket"], "grants": ["ticket:read"], "identity_issuer": "irsa"}]}
    return architecture.check(plan)


def q3_grants() -> dict:
    base = {"tools": TOOLS[:2], "agents": []}
    over = {**base, "agents": [{"id": "a", "tools": ["read_crm"], "grants": ["crm:read", "crm:write"],
                                "identity_issuer": "irsa"}]}
    under = {**base, "agents": [{"id": "a", "tools": ["read_web", "read_crm"], "grants": ["web:read"],
                                 "identity_issuer": "irsa"}]}
    return {"over": architecture.check(over), "under": architecture.check(under)}


def q4_split() -> dict:
    one = {"tools": TOOLS, "agents": [{"id": "sales-agent", "tools": ["read_web", "read_crm", "send_email"],
                                       "grants": ["web:read", "crm:read", "mail:send"], "identity_issuer": "irsa"}]}
    two = {"tools": TOOLS, "agents": [
        {"id": "web-reader", "tools": ["read_web"], "grants": ["web:read"], "identity_issuer": "irsa"},
        {"id": "crm-actor", "tools": ["read_crm", "send_email"], "grants": ["crm:read", "mail:send"],
         "identity_issuer": "irsa"}]}
    return {"one_agent": architecture.check(one), "split": architecture.check(two)}


def q5_identity() -> list[str]:
    plan = {"tools": TOOLS[:1], "agents": [{"id": "a", "tools": ["read_web"], "grants": ["web:read"],
                                            "identity_issuer": "repo_yaml"}]}
    return architecture.check(plan)
