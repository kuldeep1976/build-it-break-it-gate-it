# SPDX-License-Identifier: Apache-2.0
"""Chapter 30: the operating model as data. A RACI must give every activity exactly one Accountable role, at least
one Responsible role, and must keep approvals separate from ownership; the AI inventory must cover every deployed
system with an owner, a tier and a review date."""
from __future__ import annotations

SOD = [("approve_release", "build_system"), ("approve_risk_acceptance", "own_system"),
       ("review_threat_model", "write_threat_model")]


def check_raci(raci: dict) -> list[str]:
    """raci: {activity: {role: 'R'|'A'|'C'|'I' or 'RA'}}"""
    f = []
    for act, roles in raci.items():
        a = [r for r, v in roles.items() if "A" in v]
        if len(a) != 1:
            f.append(f"G1 {act}: needs exactly one Accountable role, has {len(a)}")
        if not any("R" in v for v in roles.values()):
            f.append(f"G2 {act}: nobody is Responsible")
    for x, y in SOD:
        if x in raci and y in raci:
            ax = {r for r, v in raci[x].items() if "A" in v or "R" in v}
            ay = {r for r, v in raci[y].items() if "A" in v or "R" in v}
            if ax & ay:
                f.append(f"G3 {x} and {y} share {sorted(ax & ay)}: separation of duties")
    return f


def check_inventory(deployed: set, inventory: list[dict], today: int) -> list[str]:
    f, listed = [], {i["system"] for i in inventory}
    f += [f"G4 {s}: deployed but not in the AI inventory" for s in sorted(deployed - listed)]
    for i in inventory:
        for k in ("owner", "tier", "next_review"):
            if not i.get(k):
                f.append(f"G5 {i['system']}: missing {k}")
        if i.get("next_review") and i["next_review"] < today:
            f.append(f"G6 {i['system']}: review overdue")
    return f
