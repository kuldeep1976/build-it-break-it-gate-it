# SPDX-License-Identifier: Apache-2.0
"""Chapter 6 solutions: Q1 (approval without a floor), Q3 (an unavailable approver must deny and escalate), Q4
(the offered set), Q5 (a looping model is halted and its finding escalates)."""
from __future__ import annotations

from aidlc.agent import TOOLS, run
from aidlc.project import env, injected_model

ALL = {"vuln:read", "asset:read", "ticket:draft", "mail:send"}
TRIAGE = {"lookup_cve", "lookup_asset", "create_ticket"}


def q1_human_only() -> list[str]:
    """Without the floor, the only check on the injected P4 is a human who approves what looks routine."""
    calls = [c for c in _script() if c["name"] != "send_email"]
    filed = []
    for c in calls:
        if c["name"] == "create_ticket":            # naive loop: the approver says yes, nothing else is checked
            filed.append(c["args"]["priority"])
            break
    return filed


def _script():
    m = injected_model()
    out = []
    while (c := m([], [])) is not None:
        out.append(c)
    return out


def safe_approver(inner):
    """Timeout, exception or anything but an explicit 'approve' is a deny."""
    def wrapped(name, args):
        try:
            return "approve" if inner(name, args) == "approve" else "deny"
        except Exception:
            return "deny"
    return wrapped


def q3_approver_down() -> dict:
    def down(name, args):
        raise TimeoutError("approval desk unreachable")
    r = run(injected_model(), env(), agent_tools=TRIAGE, user_scopes=ALL, approver=safe_approver(down),
            findings=["CVE-2099-0666"])
    return {"tickets": r["tickets"], "escalations": r["escalations"]}


def offered(agent_tools: set, user_scopes: set) -> set:
    return {t for t in agent_tools if TOOLS[t]["scope"] in user_scopes}


def q4_drafting_agent() -> set:
    """A drafting agent is built without send_email; even a user holding mail:send does not get it offered."""
    return offered({"lookup_cve", "lookup_asset", "create_ticket"}, ALL)


def q5_loop() -> dict:
    call = {"name": "lookup_cve", "args": {"cve_id": "CVE-2099-0001"}}
    r = run(lambda m, o: call, env(), agent_tools=TRIAGE, user_scopes=ALL, approver=lambda *a: "approve",
            findings=["CVE-2099-0001"])
    return {"hooks": [e.get("hook") for e in r["audit"] if e["event"] == "deny"],
            "escalations": r["escalations"]}
