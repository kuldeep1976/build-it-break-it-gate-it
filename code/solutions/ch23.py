# SPDX-License-Identifier: Apache-2.0
"""Chapter 23 solutions: Q1 (lint a bad deployment, then fix it), Q2 (an egress allow-list for SYS-02)."""
from __future__ import annotations

from aidlc import deploy

DIGEST = "@sha256:" + "a" * 64

BAD = {"services": [{"name": "hr-agent", "kind": "agent", "image": "registry.example/hr-agent:latest",
                     "env": {"VENDOR_API_KEY": "sk-XXXXXXXXXXXXXXXXXXXXXXXX", "LOG_LEVEL": "info"},
                     "workload_identity": "shared-svc", "entrypoint": "python agent.py", "egress": "all",
                     "calls_model": True, "model_route": "direct"}],
       "shared_identities": ["shared-svc"], "gateway": {}}

GOOD = {"services": [{"name": "hr-agent", "kind": "agent", "image": "registry.example/hr-agent" + DIGEST,
                      "env": {"MODEL_GATEWAY_TOKEN": "secretref:hr-agent/gateway", "LOG_LEVEL": "info"},
                      "workload_identity": "hr-reader-01", "entrypoint": "run_with_profile",
                      "egress": ["model-gateway.internal", "hr-api.internal", "vectordb.internal", "idp.internal"],
                      "calls_model": True, "model_route": "gateway"}],
        "gateway": {"monthly_cap_usd": 2000}}


def q1_lint() -> dict:
    return {"bad": [f.split(":")[0] for f in deploy.lint(BAD)], "good": deploy.lint(GOOD)}
