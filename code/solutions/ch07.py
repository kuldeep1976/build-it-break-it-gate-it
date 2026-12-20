# SPDX-License-Identifier: Apache-2.0
"""Chapter 7 solutions: Q1 (a widened grant does not widen the offer), Q2 (argument binding), Q3 (retirement by
record), Q5 (finding unused identities that were never retired)."""
from __future__ import annotations

from datetime import date

from aidlc.agent import run
from aidlc.broker import Broker, Refused
from aidlc.project import env, injected_model

TRIAGE = {"lookup_cve", "lookup_asset", "create_ticket"}


def q1_grant_widened() -> dict:
    b = Broker({"triage-01": {"vuln:read", "asset:read", "ticket:draft", "mail:send"}}, retired=set())
    b.mint("triage-01", "send_email", "mail:send", {"to": "x"})          # the broker would now allow it ...
    r = run(injected_model(), env(), agent_tools=TRIAGE,                    # ... but the manifest never offers it
            user_scopes={"vuln:read", "asset:read", "ticket:draft", "mail:send"}, approver=lambda *a: "approve",
            findings=["CVE-2099-0666"])
    denied = [e["tool"] for e in r["audit"] if e.get("hook") == "H1"]
    return {"broker_mint_ok": True, "denied_by_H1": denied}


def q2_other_host() -> str:
    b = Broker({"actor-01": {"host:isolate"}}, retired=set())
    tok = b.mint("actor-01", "isolate_host", "host:isolate", {"host_id": "HOST-17"})
    try:
        b.redeem(tok, "actor-01", "isolate_host", "host:isolate", {"host_id": "HOST-99"})
        return "isolated HOST-99"
    except Refused as e:
        return f"refused: {e}"


def q3_retired_in_manifest() -> str:
    b = Broker({"legacy-00": {"mail:send"}}, retired={"legacy-00"})      # grant still present, but retired
    try:
        b.mint("legacy-00", "send_email", "mail:send", {})
        return "minted"
    except Refused as e:
        return f"refused: {e}"


def q5_unused_not_retired(last_used: dict, retired: set, today: date, days: int = 90) -> list[str]:
    """last_used: identity -> date or None (never used). Unused for `days` or more and not retired = a finding."""
    return sorted(i for i, d in last_used.items()
                  if i not in retired and (d is None or (today - d).days >= days))
