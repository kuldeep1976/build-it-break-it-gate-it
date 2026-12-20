# SPDX-License-Identifier: Apache-2.0
"""Chapter 25 solutions: Q1 (a tool-call span with decision attributes and no content), Q3 (a token spike per run),
Q4 (content capture is opt-in)."""
from __future__ import annotations

from aidlc.observability import Tracer, cost_by_run


def q1_trace(capture: bool = False) -> dict:
    t = Tracer(capture_content=capture)
    with t.span("agent.run", run_id="r1", agent_id="triage-01"):
        with t.span("gen_ai.chat") as s:
            t.model_call(s, "pinned-model", "Triage CVE-2099-0001 for AST-100", "P1: critical asset", 1000, 50)
        with t.span("tool.call", **{"tool.name": "create_ticket", "args.sha256": "9f1c...", "hook.decision": "allow",
                                    "floor": "P1", "credential.id": "cred-7f2a", "approver": "desk-2"}):
            pass
    model = next(s for s in t.spans if s["name"] == "gen_ai.chat")
    return {"prompt": model["attrs"]["prompt"], "spans": [s["name"] for s in t.spans],
            "cost": cost_by_run(t.spans, 3.0, 15.0)}


def q3_token_spike(runs: dict, factor: float = 2.0) -> list[str]:
    """runs: run_id -> total tokens. Flag runs above factor x the median."""
    vals = sorted(runs.values())
    median = vals[len(vals) // 2]
    return sorted(r for r, v in runs.items() if v > factor * median)
