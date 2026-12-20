# SPDX-License-Identifier: Apache-2.0
"""Chapter 11: Phase 1 intake and risk tier. Tier = max(declared, capability, people impact, composition).
Unknown answers score worst and keep the intake OPEN; capabilities found in the deployed manifest override what
the owner typed (reconciliation only ever raises risk)."""
from __future__ import annotations

TIERS = ("T1", "T2", "T3")
UNKNOWN = "unknown"


def _max(*ts: str) -> str:
    return max(ts, key=TIERS.index)


def capability_tier(actions: list[dict]) -> str:
    tier = "T1"
    for a in actions:
        if a.get("effect", UNKNOWN) == "read":
            continue
        approval = a.get("approval", UNKNOWN)
        tier = _max(tier, "T2" if approval == "human" else "T3")      # unknown approval = autonomous
    return tier


def impact_tier(impact: str) -> str:
    return {"none": "T1", "informs_high_risk_decision": "T2", "determines_outcome": "T3"}.get(impact, "T3")


def composition_tier(untrusted: object, sensitive: object, external: object) -> str:
    vals = [v is True or v == UNKNOWN for v in (untrusted, sensitive, external)]
    return "T2" if all(vals) else "T1"                                  # Rule of Two broken -> at least T2


def reconcile(typed: dict, manifest_actions: list[dict]) -> dict:
    """Union of actions; for an action in both, the riskier approval wins."""
    out = {a["name"]: dict(a) for a in typed.get("actions", [])}
    for m in manifest_actions:
        t = out.get(m["name"])
        if t is None or (t.get("approval") == "human" and m.get("approval") != "human"):
            out[m["name"]] = dict(m)
    return {**typed, "actions": list(out.values())}


def assess(intake: dict, manifest_actions: list[dict] | None = None) -> dict:
    rec = reconcile(intake, manifest_actions) if manifest_actions is not None else intake
    unknowns = [k for k in ("declared_tier", "people_impact", "untrusted_input", "sensitive_data", "external_comms")
                if rec.get(k, UNKNOWN) == UNKNOWN]
    tier = _max(rec.get("declared_tier") if rec.get("declared_tier") in TIERS else "T1",
                capability_tier(rec.get("actions", [])), impact_tier(rec.get("people_impact", UNKNOWN)),
                composition_tier(rec.get("untrusted_input", UNKNOWN), rec.get("sensitive_data", UNKNOWN),
                                 rec.get("external_comms", UNKNOWN)))
    mismatch = manifest_actions is not None and rec["actions"] != intake.get("actions", [])
    outcome = "OPEN" if unknowns or mismatch or manifest_actions is None else "PASSED"
    return {"tier": tier, "outcome": outcome, "unknowns": unknowns, "manifest_mismatch": mismatch}
