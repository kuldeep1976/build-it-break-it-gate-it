# SPDX-License-Identifier: Apache-2.0
"""Chapter 13: Phase 3 checks that design decisions exist and agree with what ships. Scope laundering (a write tool
behind a ':read' scope), grants that differ from what the tools need (least privilege both ways), repo-held grants
as an identity, and the Rule of Two computed from tools, not declared."""
from __future__ import annotations

PLATFORM_ISSUERS = {"irsa", "spiffe", "azure_wi", "gcp_wi", "vault"}


def check(plan: dict) -> list[str]:
    f = []
    tools = {t["name"]: t for t in plan["tools"]}
    for t in tools.values():
        if t["kind"] != "read" and t["scope"].endswith(":read"):
            f.append(f"AR2 scope laundering: {t['name']} is {t['kind']} behind {t['scope']}")
    for agent in plan["agents"]:
        need = {tools[n]["scope"] for n in agent["tools"]}
        grant = set(agent["grants"])
        if grant != need:
            f.append(f"AR4 {agent['id']}: grants {sorted(grant)} != scopes its tools need {sorted(need)}")
        if agent.get("identity_issuer") not in PLATFORM_ISSUERS:
            f.append(f"AR3 {agent['id']}: identity '{agent.get('identity_issuer')}' is not platform-issued")
        ts = [tools[n] for n in agent["tools"]]
        if any(t.get("untrusted") for t in ts) and any(t.get("sensitive") for t in ts) \
                and any(t["kind"] == "external" for t in ts):
            f.append(f"AR7 {agent['id']}: Rule of Two broken (untrusted + sensitive + external in one agent)")
    return f
