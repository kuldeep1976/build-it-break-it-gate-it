<!-- SPDX-License-Identifier: Apache-2.0 -->
# Phase 9: Operations, Monitoring and Escalation Plan

_Template from *Build It, Break It, Gate It*, Chapter 24. Copy, fill in, and keep it in the system's repository next to the code it describes. Bind it to the system version and commit._

## Header

- **System, version, normal operating mode:** 
- **Escalation owner per shift and P1 SLA:** 
- **Dead-man's switch owner and timeout (<= 60 min):** 

## Monitors

| Signal | Data source (system of record?) | Band (low, high) | Breach action (degrade only) | Page whom |
|---|---|---|---|---|
|   |   |   |   |   |

## Mode changes

| From | To | Trigger | Who may restore | Exit evidence required |
|---|---|---|---|---|
|   |   |   |   |   |

## Human-in-the-loop assurance

| Reviewer role | Canary rate | Canary design (looks real?) | Suspension rule | Catch-rate lower bound |
|---|---|---|---|---|
|   |   |   |   |   |

## Gate checklist

- [ ] Denominators from a system of record the AI cannot write.
- [ ] Heartbeat, dead-man's switch, two-sided bands, post-hoc invariant checks.
- [ ] Automation only lowers the mode; humans restore with exit evidence.
- [ ] Reviewer metrics handled as employee personal data.
