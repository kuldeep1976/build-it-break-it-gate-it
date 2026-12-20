#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""One command-line entry point for the AIDLC checks bundled with this skill.

Usage:  python3 aidlc_check.py <command> <input.json|input.yaml|->      (prints JSON)
        python3 aidlc_check.py list                                    (lists commands and their input keys)

Inputs are JSON (or YAML if PyYAML is installed). Every check is deterministic and runs offline.
Unknown or missing values are scored as the worst case, by design."""
from __future__ import annotations

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aidlc import (anchors, architecture, deploy, evals, governance, guardrails, improvement, intake,  # noqa: E402
                   minimise, ops, regmap, release, retrieval, stats, threat_model)

SECRET_PATTERNS = {"vendor_api_key": r"\bsk-[A-Za-z0-9_\-]{20,}", "aws_access_key": r"\bAKIA[0-9A-Z]{16}\b",
                   "github_token": r"\bghp_[A-Za-z0-9]{36}\b", "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
                   "slack_token": r"\bxox[abpr]-[A-Za-z0-9-]{10,}"}


def _secrets(d):
    text = d["text"] if "text" in d else open(d["file"], encoding="utf-8", errors="replace").read()
    hits = {}
    for name, rx in SECRET_PATTERNS.items():
        n = len(re.findall(rx, text))
        if n:
            hits[name] = n                       # counts only: never echo the secret itself
    return {"findings": hits, "clean": not hits}


def _estate(d):
    e = retrieval.Estate()
    for name, chunks in d["stores"].items():
        e.register(name, [retrieval.Chunk(c["id"], c.get("text", ""), c.get("audience"), c.get("subject")) for c in chunks])
    out = {"effective_audience": {c["id"]: retrieval.effective_audience(c.get("audience"))
                                  for cs in d["stores"].values() for c in cs}}
    for s in d.get("erase", []):
        e.erase(s)
    out["residual"] = {s: e.residual(s) for s in d.get("erase", [])}
    out["unlabelled_or_unknown"] = sorted({c["id"] for cs in d["stores"].values() for c in cs
                                           if c.get("audience") not in retrieval.AUDIENCES})
    return out


def _score(d):
    m = evals.score([evals.Case(c["id"], c["expected"]) for c in d["cases"]],
                    [evals.Result(r["id"], r["predicted"], r.get("source", "model")) for r in d["results"]])
    t = d.get("threshold", 0.9)
    g = stats.gate(m["p1_hits"], m["p1_n"], t) if m["p1_n"] else {"verdict": "FAIL", "reason": "no P1 cases"}
    hard = ["severe miss: hard block"] if m["severe_misses"] else []
    return {"metrics": m, "p1_gate": g, "hard_blocks": hard,
            "outcome": "FAIL" if hard else g["verdict"],
            "critical_slice_needed_zero_failures": stats.zero_failure_n(t)}


def _grade(d):
    reg = d["register"]
    return {"grades": {g.get("name", str(i)): guardrails.grade(g) for i, g in enumerate(reg)},
            "critical_harms_without_relied_on": guardrails.critical_harms_covered(reg, set(d.get("critical_harms", [])))}


COMMANDS = {
    "intake": ("P1 intake and risk tier. keys: intake{...}, manifest_actions[] (optional)",
               lambda d: intake.assess(d["intake"], d.get("manifest_actions"))),
    "derive": ("P2 derive-don't-drop. keys: finding{cve_id,cvss,asset_id,description}, register{asset_id:{tier}}",
               lambda d: minimise.derive(d["finding"], d["register"])),
    "outbound": ("P2 allow-list + tripwire. keys: payload{}",
                 lambda d: _try(lambda: minimise.outbound(d["payload"]), minimise.Blocked)),
    "architecture": ("P3 identity rules AR2/AR3/AR4/AR7. keys: tools[], agents[]",
                     lambda d: {"findings": architecture.check(d), "ready": not architecture.check(d)}),
    "data-estate": ("P4 label floors + erasure residual. keys: stores{name:[{id,text,audience,subject}]}, erase[]",
                    _estate),
    "guardrails": ("P5 guardrail grades + Critical-harm coverage. keys: register[], critical_harms[]", _grade),
    "eval-score": ("P6 security-weighted score + lower-bound gate. keys: cases[{id,expected}], "
                   "results[{id,predicted,source}], threshold", _score),
    "stats-gate": ("P6 Clopper-Pearson gate. keys: k, n, threshold", lambda d: stats.gate(d["k"], d["n"], d["threshold"])),
    "sample-size": ("P6 critical-slice size. keys: threshold",
                    lambda d: {"zero_failures": stats.zero_failure_n(d["threshold"])}),
    "mcnemar": ("P6 paired regression p-value. keys: b (passed->fail), c (fail->pass)",
                lambda d: {"p_regression": round(stats.mcnemar_regression_p(d["b"], d["c"]), 4)}),
    "threat-model": ("P7 threat-model lint R1/R3/R5/R6/R7/R8. keys: tm{owner,reviewer,harms,threats}, existing_tests[]",
                     lambda d: threat_model.check(d["tm"], set(d.get("existing_tests", [])))),
    "release-profile": ("P8 profile rules RP0-RP8. keys: profile{}, approved_tier",
                        lambda d: {"findings": release.profile_rules(d["profile"], d["approved_tier"])}),
    "readiness": ("P8 readiness dossier. keys: system, commit, declared_tier, p1_tier, records{}",
                  lambda d: release.readiness(d)),
    "deploy": ("Deployment lint D1-D6. keys: services[], gateway{}, shared_identities[]",
               lambda d: {"findings": deploy.lint(d)}),
    "secrets": ("Secret patterns (counts only). keys: text | file", _secrets),
    "ops": ("P9 daily monitor. keys: findings_in_system_of_record[], handled_ids[], escalations, "
            "last_heartbeat_age_min, monitor_last_seen_age_min, band[lo,hi]",
            lambda d: ops.evaluate({**d, "band": tuple(d["band"])})),
    "regmap": ("Regulatory routing. keys: flags[]", lambda d: {"obligations": regmap.obligations(set(d["flags"]))}),
    "anchors": ("Framework-anchor lint A0-A6. keys: spine{artefact:[anchor]}, registry[], review[]",
                lambda d: {"findings": anchors.lint(d["spine"], set(d["registry"]), d["review"])}),
    "raci": ("RACI checks G1-G3. keys: raci{activity:{role:R|A|C|I|RA}}",
             lambda d: {"findings": governance.check_raci(d["raci"])}),
    "inventory": ("AI inventory checks G4-G6. keys: deployed[], inventory[], today (day number)",
                  lambda d: {"findings": governance.check_inventory(set(d["deployed"]), d["inventory"], d["today"])}),
    "change": ("P10 change triggers. keys: changes[]", lambda d: {"rerun": improvement.rerun_required(d["changes"])}),
    "drift": ("P10 PSI drift. keys: expected{}, actual{}",
              lambda d: (lambda v: {"psi": v, "level": improvement.drift_level(v)})(improvement.psi(d["expected"], d["actual"]))),
}


def _try(fn, exc):
    try:
        return {"result": fn(), "blocked": False}
    except exc as e:
        return {"blocked": True, "reason": str(e)}


def _load(path):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        import yaml                              # optional: only needed for YAML input
        return yaml.safe_load(raw)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help", "list"):
        print(json.dumps({k: v[0] for k, v in COMMANDS.items()}, indent=2))
        return 0
    if argv[1] not in COMMANDS or len(argv) < 3:
        print(json.dumps({"error": f"usage: aidlc_check.py <{'|'.join(COMMANDS)}> <input>"}))
        return 2
    try:
        print(json.dumps(COMMANDS[argv[1]][1](_load(argv[2])), indent=2, default=str))
        return 0
    except (KeyError, TypeError, ValueError) as e:
        print(json.dumps({"error": f"input problem: {type(e).__name__}: {e}"}))
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
