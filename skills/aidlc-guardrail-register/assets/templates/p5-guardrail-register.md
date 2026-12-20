<!-- SPDX-License-Identifier: Apache-2.0 -->
# Phase 5: Guardrail Register

_Template from *Build It, Break It, Gate It*, Chapter 15. Copy, fill in, and keep it in the system's repository next to the code it describes. Bind it to the system version and commit._

## Header

- **System and version:** 
- **Prompt registry: production prompt hash and approver:** 

## Register

| Guardrail | What does it read? | Who can write that? | On failure (fail closed / open) | Detects attacker content? (Y/N) | Attack test (k/n, date) | Grade (NOT_A_CONTROL / CONDITIONAL / RELIED_ON) | Harms covered |
|---|---|---|---|---|---|---|---|
|   |   |   |   |   |   |   |   |

## Coverage of Critical harms

| Harm ID | RELIED_ON guardrail(s) | Gap? (Y/N) |
|---|---|---|
|   |   |   |

## Gate checklist

- [ ] No claim or fail-open check graded above NOT_A_CONTROL.
- [ ] Detectors of attacker content are at most CONDITIONAL.
- [ ] Every Critical harm has at least one RELIED_ON guardrail.
- [ ] Model choice recorded as an ADR with evaluation evidence.
