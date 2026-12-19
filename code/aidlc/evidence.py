# SPDX-License-Identifier: Apache-2.0
"""Chapter 10: verify the evidence, then read the number. An eval report counts only if its attestation is valid,
from the CI evaluator role, and bound to the exact report bytes, plan, commit and an unused run id. Lab signing uses
HMAC (stdlib); production uses asymmetric or keyless signing so the checker never holds a signing key."""
from __future__ import annotations

import hashlib
import hmac
import json


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def attest(key: bytes, role: str, report: bytes, plan_sha: str, commit: str, run_id: str) -> dict:
    body = {"role": role, "subject_sha256": sha256(report), "plan_sha256": plan_sha, "commit": commit,
            "run_id": run_id}
    sig = hmac.new(key, json.dumps(body, sort_keys=True).encode(), "sha256").hexdigest()
    return {"body": body, "sig": sig}


def verify(att: dict, key: bytes, report: bytes, plan_sha: str, commit: str, used_run_ids: set) -> list[str]:
    b, f = att["body"], []
    good = hmac.new(key, json.dumps(b, sort_keys=True).encode(), "sha256").hexdigest()
    if not hmac.compare_digest(good, att["sig"]):
        return ["A1 bad signature"]
    if b["role"] != "ci-evaluator":
        f.append("A2 not signed by the CI evaluator role")
    if b["subject_sha256"] != sha256(report):
        f.append("A3 report bytes differ from the attested subject")
    if b["plan_sha256"] != plan_sha:
        f.append("A4 report was produced under a different plan")
    if b["commit"] != commit:
        f.append("A5 report belongs to a different commit")
    if b["run_id"] in used_run_ids:
        f.append("A7 run id replayed")
    return f


def decide(att, key, report: bytes, plan_sha, commit, used, read_metric) -> dict:
    findings = verify(att, key, report, plan_sha, commit, used)
    if findings:                                       # the metric is never read on bad evidence
        return {"outcome": "NO_GO", "findings": findings}
    used.add(att["body"]["run_id"])
    ok = read_metric(json.loads(report))
    return {"outcome": "GO" if ok else "NO_GO", "findings": [] if ok else ["metric gate failed"]}
