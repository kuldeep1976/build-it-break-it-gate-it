# Phase 8: Release Profiles and Readiness

**Learning objective.** Gate production configuration with rules that hold even against valid signatures, and compute release readiness from bound phase records.

## Why this matters

Gates that are each correct can compose into a wrong release: an approved threat model for last month's commit, a green evaluation on a different tier, a production profile with the floor switched off "for debugging". Phase 8 checks binding, not quality.

## Core concepts

**Signatures say who approved; rules say what can never be approved.** The release profile is signed by two roles with distinct keys (register owner, release manager). Its rules still hold under valid signatures:

| Rule | Never allowed |
|---|---|
| RP0 | Unknown or missing keys |
| RP1 | Floor, register guard or escalation not literally `true` (not "yes", not 1) |
| RP3 | Safety evidence fetched by the model instead of the loop |
| RP5 | A non-human or unbounded approver |
| RP6 | Budgets outside minimum *and* maximum (a starved budget silently drops work) |
| RP8 | A tier different from the approved one |
| RP11/12 | Grants or witness registry differing from the pinned digests |

**Pin twice.** At release, and again when the agent binds at run time. Make the profile-checking entry point the only way to start the agent.

**Readiness dossier.** Lists every tier-required record by hash. The gate checks completeness, binding (system, version, commit, tier, intake), freshness, typed risk acceptance, separation of duties and evidence type. Outcome precedence: NO GO > PRACTICE PASS > CONDITIONAL GO > GO.

**Tier of record = max(declared, P1).** A dossier declaring a lower tier than P1 computed is itself a finding.

**Operations before release.** An escalation owner with a P1 SLA, the operations plan and the rollback plan are release prerequisites, not follow-ups.

## Practical demonstration

```python
release.profile_rules({**GOOD, "floor_enabled": "yes"}, "T2")   # RP1
# GO / CONDITIONAL_GO / PRACTICE_PASS / NO_GO
release.readiness(dossier)
```

## Security, privacy and governance

- Release authorisation anchors on NIST AI RMF MANAGE 1.1; MANAGE 2.4 is decommissioning and belongs to the rollback plan (Chapter 29).
- Transparency obligations (for example EU AI Act Article 50) are flag-driven artefacts: a P1 flag makes the notice a release requirement.

**Running example.** SYS-01A's dossier is complete and bound to one commit, but its evaluation evidence is from a scripted model, so the outcome is PRACTICE_PASS. The release manager cannot sign it into GO; only live, attested evidence can (Chapter 33).

## Enterprise use case

**"Show me why this is allowed to be in production" (45 minutes).** Production config, who approved it, what stops someone switching the floor off, which records it is bound to, who owns the escalation queue tonight.

## Key takeaways

- Rules beat signatures for the things that must never happen.
- Readiness is about binding records to what ships.
- Operations and rollback are prerequisites of release.

## Practical questions

1. Write a profile that is validly signed yet weakens a control. Which rule catches it?
2. Why is a *minimum* budget a security control?
3. A dossier contains an approved threat model for the previous commit. Which check fails, and why does it matter?
4. List the records you would require at T3 that you would not at T2.
