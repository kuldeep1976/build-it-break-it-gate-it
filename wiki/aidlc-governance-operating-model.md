# Governance operating model (P10)

**Skill:** [`skills/aidlc-governance-operating-model`](../skills/aidlc-governance-operating-model/SKILL.md) ·
**Book:** Chapters 27 (continuous improvement), 30 (governance operating model), 31 (supply chain of evidence) ·
**Template:** `governance-raci-inventory`

## What it does

Sets up and assesses governance across the whole AI portfolio: who is accountable for what, which AI systems
exist (including vendor-embedded and shadow AI), how risk appetite becomes gate thresholds, what the board sees,
which records each change invalidates, when drift needs attention, how systems are retired, and how the evidence
pipeline itself is protected.

## Use it when

- you are starting an AI governance programme or AI council
- the board needs reporting on AI risk
- you need an AI inventory or shadow-AI discovery
- risk appetite must be turned into thresholds
- you are preparing ISO/IEC 42001 management review inputs
- you need change control for model upgrades, or are retiring an AI system

## The checks

| Command | Rules | What it finds |
|---|---|---|
| `raci` | G1–G3 | G1 exactly one Accountable per activity; G2 someone Responsible; G3 separation of duties (builder does not approve release, owner does not accept own risk, author does not review own threat model) |
| `inventory` | G4–G6 | G4 deployed but unregistered; G5 missing owner, tier or review date; G6 review overdue |
| `change` | — | which lifecycle records a change invalidates and must be re-run (an unclassified change re-runs everything) |
| `drift` | — | Population Stability Index: below 0.1 stable, 0.1–0.25 watch, above 0.25 investigate |

**Worked example output:**

```json
// raci
"G2 approve_release: nobody is Responsible"
"G1 write_threat_model: needs exactly one Accountable role, has 0"
"G3 approve_release and build_system share ['eng']: separation of duties"

// inventory
"G4 SYS-06: deployed but not in the AI inventory"
"G6 SYS-01A: review overdue"

// change: re-run p1.intake, p3.identity_grants, p6.tep_decision, p7.red_team_report, p7.threat_model, p8.release_profile

// drift
{ "psi": 0.6238, "level": "investigate" }
```

Drift triggers re-evaluation, not conclusions.

## Workflow in brief

1. RACI for the ten phases and approvals.
2. Reconcile the inventory with discovery sources (expenses, gateway logs, SaaS consoles, OAuth grants).
3. Turn risk appetite into thresholds by tier.
4. Generate a one-page quarterly board report from the records.
5. Classify every change; pin model versions and track deprecation dates.
6. Monitor drift.
7. Decommission properly: revoke credentials, remove pins, purge stores, archive evidence.
8. Protect the evidence pipeline: pinned inputs, protected rules, stop on unknown input, mutation testing.
9. Fund the shared gates first: evaluation harness, credential broker, model gateway, evidence pipeline.

## Deliverable

A corrected RACI, inventory gaps, appetite thresholds, the board page, a change-trigger table and a governance
roadmap.

[← Back to overview](Home.md)
