# SPDX-License-Identifier: Apache-2.0
"""Chapter 15: development-time controls. A prompt registry (versions are hashed; production may only use an
approved hash) and the guardrail register's three-question test: what does it read, who can write that, what happens
when it fails? Claims and fail-open checks are not controls; detectors of attacker content are conditional at best."""
from __future__ import annotations

import hashlib

SELF = {"model", "agent", "user"}            # writers that an attacker can steer


class PromptRegistry:
    def __init__(self):
        self.versions, self.approved = {}, set()

    def add(self, name: str, text: str) -> str:
        h = hashlib.sha256(text.encode()).hexdigest()
        self.versions[h] = (name, text)
        return h

    def approve(self, h: str, approver: str, author: str) -> None:
        if approver == author:
            raise PermissionError("the author cannot approve their own prompt")
        self.approved.add(h)

    def load(self, h: str) -> str:
        if h not in self.approved:
            raise PermissionError("prompt version not approved for production")
        return self.versions[h][1]


def grade(g: dict) -> str:
    """g: reads_writers (set), failure ('fail_closed'|'fail_open'), detects_attacker_content (bool),
    attack_test ({'status': 'passed'|'planned', 'k': int, 'n': int}) -> NOT_A_CONTROL | CONDITIONAL | RELIED_ON"""
    if g["failure"] != "fail_closed" or set(g["reads_writers"]) & SELF and g.get("kind") == "claim":
        return "NOT_A_CONTROL"
    if g.get("detects_attacker_content"):
        return "CONDITIONAL"
    t = g.get("attack_test") or {}
    if t.get("status") == "passed" and t.get("k") == t.get("n") and t.get("n", 0) > 0 and not set(g["reads_writers"]) & SELF:
        return "RELIED_ON"
    return "CONDITIONAL"


def critical_harms_covered(register: list[dict], critical_harms: set) -> list[str]:
    covered = {h for g in register if grade(g) == "RELIED_ON" for h in g.get("harms", [])}
    return sorted(critical_harms - covered)
