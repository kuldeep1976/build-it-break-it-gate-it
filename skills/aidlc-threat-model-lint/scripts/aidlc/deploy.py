# SPDX-License-Identifier: Apache-2.0
"""Chapter 23: lint a deployment description before it ships. Images pinned by digest, no secrets in environment
files or images, one workload identity per agent, deny-by-default egress with an allow-list, model calls only through
a gateway with a spend cap, and the profile-checking entry point as the only way to start the agent."""
from __future__ import annotations

import re

SECRETISH = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.I)


def lint(d: dict) -> list[str]:
    f = []
    for svc in d["services"]:
        n = svc["name"]
        if not re.search(r"@sha256:[0-9a-f]{64}$", svc["image"]):
            f.append(f"D1 {n}: image not pinned by digest")
        for k, v in svc.get("env", {}).items():
            if SECRETISH.search(k) and not str(v).startswith("secretref:"):
                f.append(f"D2 {n}: {k} is a literal secret; use a secret-manager reference")
        if svc.get("kind") == "agent":
            if not svc.get("workload_identity") or svc["workload_identity"] in d.get("shared_identities", []):
                f.append(f"D3 {n}: needs its own workload identity")
            if svc.get("entrypoint") != "run_with_profile":
                f.append(f"D6 {n}: must start through the profile-checking entry point")
        eg = svc.get("egress", "all")
        if eg == "all" or "*" in eg:
            f.append(f"D4 {n}: egress must be deny-by-default with an allow-list")
        if svc.get("calls_model") and svc.get("model_route") != "gateway":
            f.append(f"D5 {n}: model calls must go through the gateway")
    gw = d.get("gateway", {})
    if any(s.get("calls_model") for s in d["services"]) and not gw.get("monthly_cap_usd"):
        f.append("D5 gateway: no spend cap")
    return f
