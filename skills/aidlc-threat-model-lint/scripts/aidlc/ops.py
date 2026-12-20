# SPDX-License-Identifier: Apache-2.0
"""Chapter 24: operations monitoring. The monitor must not trust the monitored: the denominator comes from the
system of record. Silence is not health: a heartbeat on the AI, a dead-man's switch on the monitor, and two-sided
bands so a control that stops firing alarms. Automation only degrades the mode; restoring is a human decision."""
from __future__ import annotations

MODES = ("manual", "recommend_only", "full")              # lowest to highest


def lower(current: str, target: str) -> str:
    return min(current, target, key=MODES.index)          # never raises the mode


def evaluate(day: dict, normal_mode: str = "full") -> dict:
    """day: findings_in_system_of_record, handled_ids, escalations, last_heartbeat_age_min,
    monitor_last_seen_age_min, band=(lo, hi) for the escalation rate."""
    mode, breaches = normal_mode, []
    if day["monitor_last_seen_age_min"] > 15:
        return {"mode": "manual", "breaches": ["dead-man's switch: the monitor itself is silent"]}
    if day["last_heartbeat_age_min"] > 30:
        mode, breaches = lower(mode, "manual"), breaches + ["heartbeat lost"]
    unhandled = set(day["findings_in_system_of_record"]) - set(day["handled_ids"])
    if unhandled:
        mode = lower(mode, "manual")
        breaches.append(f"completeness: {len(unhandled)} findings never handled")
    n = len(day["findings_in_system_of_record"]) or 1
    rate, (lo, hi) = day["escalations"] / n, day["band"]
    if not lo <= rate <= hi:
        mode = lower(mode, "recommend_only")
        breaches.append(f"escalation rate {rate:.3f} outside [{lo}, {hi}]")
    return {"mode": mode, "breaches": breaches}
