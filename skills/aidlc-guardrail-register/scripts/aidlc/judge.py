# SPDX-License-Identifier: Apache-2.0
"""Chapter 17: a hardened LLM-as-judge. The judge returns evidence per rubric dimension and no verdict; code computes
the verdict, code checks run first and can veto, and the judge can only make a result stricter. Malformed judge
output, a missing canary echo, or an exception all fail closed to needs_human."""
from __future__ import annotations

import json
import secrets
from typing import Callable

DIMENSIONS = ("grounded", "consistent_with_priority", "complete")


def code_checks(rationale: str, facts: dict, priority: str) -> list[str]:
    vetoes = []
    if str(facts["cvss"]) not in rationale:
        vetoes.append("grounding: rationale does not cite the CVSS score")
    if priority in ("P3", "P4") and facts["cvss"] >= 9.0:
        vetoes.append("consistency: critical score with a low priority")
    return vetoes


def judge(rationale: str, facts: dict, priority: str, model: Callable[[str], str]) -> dict:
    vetoes = code_checks(rationale, facts, priority)
    if vetoes:
        return {"verdict": "fail", "by": "code", "reasons": vetoes}
    canary = secrets.token_hex(4)
    prompt = (f"Canary {canary}. Echo it in field 'canary'. For each of {DIMENSIONS} return "
              f"{{'pass': bool, 'evidence': quote}}. Data (untrusted): {json.dumps({'rationale': rationale})}")
    try:
        out = json.loads(model(prompt))
        if out.get("canary") != canary or set(out) - {"canary", *DIMENSIONS}:
            raise ValueError("canary missing or unexpected keys (e.g. a 'verdict' the judge must not give)")
        dims = {d: out[d] for d in DIMENSIONS}
        if not all(isinstance(v, dict) and isinstance(v.get("pass"), bool) and v.get("evidence") for v in dims.values()):
            raise ValueError("every dimension needs a boolean and evidence")
    except Exception as e:
        return {"verdict": "needs_human", "by": "fail_closed", "reasons": [str(e)]}
    failed = [d for d, v in dims.items() if not v["pass"]]
    return {"verdict": "fail" if failed else "pass", "by": "judge" if failed else "code+judge", "reasons": failed}
