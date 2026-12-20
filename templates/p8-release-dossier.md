<!-- SPDX-License-Identifier: Apache-2.0 -->
# Phase 8: Release Profile and Readiness Dossier

_Template from *Build It, Break It, Gate It*, Chapter 22. Copy, fill in, and keep it in the system's repository next to the code it describes. Bind it to the system version and commit._

## Header

- **System, version, commit:** 
- **Declared tier / P1 tier / tier of record (max):** 
- **Release manager and register owner (two signers, distinct keys); third signer at T3:** 

## Release profile

| Key | Value | Rule |
|---|---|---|
|   |   |   |

## Records (by hash)

| Record | Hash | System | Commit | Status (approved / conditional) | Evidence (live / mock) | Approver (not owner) | Risk acceptance expiry (<= 90 days) |
|---|---|---|---|---|---|---|---|
|   |   |   |   |   |   |   |   |

## Operations prerequisites

| Escalation owner and P1 SLA | Operations plan reference | Rollback: previous image digest, profile, grants |
|---|---|---|
|   |   |   |

## Gate checklist

- [ ] Floor, register guard and escalation literally true (RP1).
- [ ] No unknown keys (RP0); budgets within min and max (RP6); tier equals approved (RP8).
- [ ] All tier-required records present and bound to this commit.
- [ ] Never-acceptable records are approved, not conditional.
- [ ] Mock evidence gives at most PRACTICE_PASS.
