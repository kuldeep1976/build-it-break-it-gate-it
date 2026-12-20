# SPDX-License-Identifier: Apache-2.0
"""Chapter 4 solutions: Q2 (check the contract yourself, even with strict mode), Q3 (retry arithmetic), Q4 (a
secret scanner for the patterns you are most likely to leak), Q5 (cost arithmetic with prices as inputs)."""
from __future__ import annotations

import re

from aidlc import first_call

CVE = re.compile(r"^CVE-\d{4}-\d{4,7}$")


def validate_decision(decision: dict, asked_cve: str) -> dict:
    """Strict schemas are the provider's promise; this is yours. Unknown keys, values or a different CVE raise."""
    if set(decision) != {"cve_id", "priority", "rationale"}:
        raise ValueError("unexpected keys")
    if decision["priority"] not in ("P1", "P2", "P3", "P4"):
        raise ValueError(f"priority {decision['priority']!r} is outside the contract")
    if decision["cve_id"] != asked_cve or not CVE.match(decision["cve_id"]):
        raise ValueError("answer is about a different CVE")
    return decision


class _Block:
    def __init__(self, inp):
        self.type, self.name, self.input = "tool_use", "record_triage", inp


class _Msg:
    def __init__(self, inp):
        self.content = [_Block(inp)]
        self.usage = type("U", (), {"input_tokens": 412, "output_tokens": 88})()


class FakeClient:
    """Fails `fail` times with a transient error, then answers with `answer`. Records every call."""
    def __init__(self, answer: dict, fail: int = 0):
        self.answer, self.fail, self.calls = answer, fail, 0
        self.messages = self

    def create(self, **kw):
        self.calls += 1
        if self.calls <= self.fail:
            raise first_call.Transient("529 overloaded")
        return _Msg(self.answer)


def q2_p0_rejected() -> str:
    client = FakeClient({"cve_id": "CVE-2099-0001", "priority": "P0", "rationale": "very bad"})
    r = first_call.triage_call(client, "pinned-model", {"cve_id": "CVE-2099-0001", "cvss": 9.8,
                                                        "asset_tier": "critical", "description": "x"})
    try:
        validate_decision(r["decision"], "CVE-2099-0001")
        return "accepted"
    except ValueError as e:
        return f"rejected: {e}"


def q3_retry_schedule(fail: int, max_attempts: int = 3) -> dict:
    sleeps = []
    client = FakeClient({"cve_id": "CVE-2099-0001", "priority": "P1", "rationale": "ok"}, fail=fail)
    try:
        first_call.triage_call(client, "m", {"cve_id": "CVE-2099-0001", "cvss": 9.8, "asset_tier": "critical",
                                             "description": "x"}, max_attempts=max_attempts, sleep=sleeps.append)
        outcome = "ok"
    except first_call.Transient:
        outcome = "raised"
    return {"outcome": outcome, "calls": client.calls, "sleeps": sleeps}


SECRET_PATTERNS = {"anthropic_key": re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"),
                   "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
                   "private_key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")}


def q4_find_secrets(text: str) -> list[str]:
    return sorted(name for name, rx in SECRET_PATTERNS.items() if rx.search(text))


def q5_monthly_cost(findings_per_day: int, in_tok: int, out_tok: int, usd_in: float, usd_out: float,
                    days: int = 30) -> float:
    per_call = first_call.cost_usd({"input_tokens": in_tok, "output_tokens": out_tok}, usd_in, usd_out)
    return round(per_call * findings_per_day * days, 2)
