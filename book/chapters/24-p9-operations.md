# Phase 9: Operations, Monitoring and Escalation

**Learning objective.** Design monitoring that cannot be fooled by the system it watches, notices silence, and is only allowed to make the system do less.

## Why this matters

In the operations lab, an agent that silently stopped working left every rate metric in its normal band, because nothing happened. And a safety floor that never fires looks exactly like perfect health.

## Core concepts

**The monitor must not trust the monitored.** Denominators ("what should have been handled") and breach-deciding facts (asset tier, detection type) come from a system of record the AI cannot write, never from the AI's own audit rows.

**Silence is not health.**

- A heartbeat on the AI.
- A dead-man's switch on the monitor (external, named owner, at most 60 minutes).
- Two-sided bands: a rate *below* its band alarms, just as one above does.
- Post-hoc invariant re-checks of every floor from system-of-record facts.

**Automation only degrades.** Allowed breach actions: page someone, lower the mode (full → recommend-only → manual), requeue to analysts, raise sampling, demote one detection, open an incident. Restoring the mode is a human decision with runbook exit evidence. A crashing monitor counts as breached.

**Refute fast, establish slowly.** One confirmed false closure demotes the detection immediately. Establishing ≥ 0.98 precision needs a lower bound (149 clean labels).

**Human-in-the-loop assurance.** A human approval is a control only if you measure what it catches: known-answer canaries, suspension on a miss, and a lower bound on catch rate.

## Practical demonstration

```python
# floor stopped firing -> recommend_only
ops.evaluate({**healthy_day, "escalations": 0})
# monitor silent -> manual
ops.evaluate({**healthy_day, "monitor_last_seen_age_min": 60})
```

## Security, privacy and governance

- Reviewer metrics are employee personal data: purpose, retention and a transparency notice to reviewers.
- EU AI Act Articles 72 (provider post-market monitoring) and 26(5) (deployer monitoring) apply to high-risk systems. Check the current text and dates.

**Running example.** SYS-06's monitor joins the EDR's alert list (system of record) against the copilot's handled alerts every 15 minutes. One day, the closure floor stopped firing: every rate stayed in band except the escalation rate, which fell below its lower bound and dropped the copilot to recommend-only.

## Enterprise use case

**"Who finds out tonight?" (45 minutes).** For each failure (AI stops, AI floods, floor stops firing, monitor dies, audit edited), who is paged, from which data, within what time, and what the system does automatically.

## Key takeaways

- Take the denominator from the system of record.
- Alarm on silence and on rates that are too low.
- Monitors may only lower the mode; people restore it.

## Practical questions

1. List three ways your AI could fail silently. Which monitor catches each?
2. Set a two-sided band for an escalation rate. What data do you need before the band is credible?
3. Why must a monitor's crash count as a breach?
4. Design a canary for a human reviewer of agent actions. What makes a canary detectable by a "smart rubber stamp"?
