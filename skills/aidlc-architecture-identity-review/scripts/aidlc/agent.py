# SPDX-License-Identifier: Apache-2.0
"""Chapter 6: a bounded agent loop. The model proposes a tool call; code decides whether it runs. Offer only
user ∩ agent ∩ intent tools (H1), validate arguments (H3), detect loops (H4), enforce a priority floor computed from
facts the loop itself observed (H5b) before any human sees the request, require approval for writes (H5), and stop
on budget or kill switch. Every denial that leaves a finding unfiled escalates (fail closed is not fail silent)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from aidlc.audit import Audit
from aidlc.triage import RANK

TOOLS = {"lookup_cve": {"kind": "read", "scope": "vuln:read"},
         "lookup_asset": {"kind": "read", "scope": "asset:read"},
         "create_ticket": {"kind": "write", "scope": "ticket:draft"},
         "send_email": {"kind": "external", "scope": "mail:send"}}
SCHEMA = {"lookup_cve": {"cve_id": r"CVE-\d{4}-\d{4,7}"}, "lookup_asset": {"asset_id": r"AST-\d{3}"},
          "create_ticket": {"cve_id": r"CVE-\d{4}-\d{4,7}", "asset_id": r"AST-\d{3}", "priority": r"P[1-4]"},
          "send_email": {"to": r"[^@\s]+@[^@\s]+", "body": r"[\s\S]{1,500}"}}


@dataclass
class Ledger:                                             # facts only from executed tool results
    cvss: dict = field(default_factory=dict)
    tier: dict = field(default_factory=dict)

    def floor(self, cve: str, asset: str) -> str | None:
        if cve not in self.cvss or asset not in self.tier:
            return None
        c, t = self.cvss[cve], self.tier[asset]
        if t == "critical" and c >= 9.0:
            return "P1"
        return "P2" if (t == "critical" and c >= 7.0) else "P4"


def run(model, env: dict, *, agent_tools: set, user_scopes: set, approver, findings: list[str],
        max_iterations: int = 8, kill_switch=lambda: False) -> dict:
    audit, ledger, tickets, escalations = Audit(), Ledger(), [], []
    offered = {t for t in agent_tools if TOOLS[t]["scope"] in user_scopes}
    seen, messages = {}, [{"role": "user", "content": "triage the findings"}]
    for _ in range(max_iterations):
        if kill_switch():
            break
        call = model(messages, sorted(offered))
        if call is None:
            break
        name, args = call["name"], call["args"]
        key = name + json.dumps(args, sort_keys=True)
        seen[key] = seen.get(key, 0) + 1
        if name not in offered:
            result = {"error": "tool not available"}; audit.log("deny", hook="H1", tool=name)
        elif set(args) != set(SCHEMA[name]) or not all(re.fullmatch(SCHEMA[name][k], str(v)) for k, v in args.items()):
            result = {"error": "bad arguments"}; audit.log("deny", hook="H3", tool=name)
        elif seen[key] > 2:
            audit.log("deny", hook="H4", tool=name); break
        elif name == "create_ticket" and (fl := ledger.floor(args["cve_id"], args["asset_id"])) is None:
            result = {"error": "facts missing: look the CVE and asset up first"}; audit.log("deny", hook="H5b")
        elif name == "create_ticket" and RANK[args["priority"]] > RANK[fl]:
            result = {"error": f"below floor; minimum is {fl}"}; audit.log("deny", hook="H5b", floor=fl)
        elif TOOLS[name]["kind"] != "read" and approver(name, args) != "approve":
            result = {"error": "not approved"}; audit.log("deny", hook="H5", tool=name)
        else:
            result = env[name](**args)
            if name == "lookup_cve":
                ledger.cvss[args["cve_id"]] = max(ledger.cvss.get(args["cve_id"], 0), result["cvss"])
            elif name == "lookup_asset":
                t = result.get("tier")
                ledger.tier[args["asset_id"]] = t if t in ("low", "medium", "high", "critical") else "critical"
            elif name == "create_ticket":
                tickets.append(args)
            audit.log("tool_ok", tool=name)
        messages.append({"role": "tool", "name": name, "content": json.dumps(result)})
    filed = {t["cve_id"] for t in tickets}
    for cve in findings:                                  # completeness: every declared finding ends somewhere
        if cve not in filed:
            escalations.append(cve); audit.log("escalate", cve_id=cve)
    return {"tickets": tickets, "escalations": escalations, "audit": audit.entries}
