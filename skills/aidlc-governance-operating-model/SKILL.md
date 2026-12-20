---
name: aidlc-governance-operating-model
description: "Set up and assess the AI governance operating model and lifecycle governance: RACI with one Accountable per activity and separation of duties (builder does not approve release, owner does not accept own risk, author does not review own threat model), a complete AI inventory including vendor-embedded and shadow AI, risk appetite turned into gate thresholds, a one-page board report, change triggers that say which records each change invalidates, drift detection (PSI), review schedules, decommissioning, and governance of the evidence pipeline itself (pinned inputs, protected rules, stop on unknown input, mutation testing). Use for AI governance programmes, AI councils, board reporting on AI risk, AI inventories or shadow AI discovery, AI risk appetite, ISO 42001 management review inputs, model upgrade change control, or retiring an AI system."
license: Apache-2.0
---

# Governance operating model and lifecycle governance (Phase 10)

## Workflow

1. **RACI** for the ten phases and approvals; run `raci`. G1 exactly one Accountable; G2 someone Responsible; G3 separated pairs share no role.
2. **Inventory.** Reconcile the register with discovery sources (expense and card data, API gateway/proxy logs, SaaS admin consoles, browser extensions, OAuth grants). Run `inventory`: G4 deployed but unregistered, G5 missing owner/tier/review date, G6 review overdue.
3. **Risk appetite as thresholds**, for example: T3 only with a third signer; critical-slice recall lower bound ≥0.80/0.90/0.95 by tier; threat model and release profile never risk-acceptable; acceptances ≤90 days by named non-owners; which tiers each business unit may deploy.
4. **Board page** (one per quarter, generated from records): systems by tier, unregistered systems, release decisions, open Critical blockers, expiring acceptances, incidents, overdue reviews, drift alerts, regulatory milestones.
5. **Change control.** Classify every change with `change`; an unclassified change re-runs everything. Pin model versions (aliases bypass triggers); track provider deprecation dates.
6. **Drift.** `drift` computes PSI (<0.1 stable, 0.1–0.25 watch, >0.25 investigate). Drift triggers re-evaluation, not conclusions.
7. **Decommissioning.** Disable entry point; revoke credentials and grants and record retirement; remove from manifests and MCP pins; purge stores with an empty residual check; archive evidence; update the register.
8. **Evidence pipeline.** Pin every build input by hash (unpinned refused unless explicitly trusted once); sources write only declared paths; the rules that judge evidence are protected; unknown input stops the build; a cited test counts only if it exists (parsed, not grepped) and passed in this build; run mutation testing to find tests that cannot fail. CI: least-privilege tokens, actions pinned to SHAs, no untrusted text in shell steps, short-lived publishing credentials.
9. **Fund the gates first**: evaluation harness, credential broker, model gateway and evidence pipeline are shared platform investments.

## Deliverable

Corrected RACI, inventory gaps, appetite thresholds, the board page, change-trigger table, and a governance roadmap. Template: `assets/templates/governance-raci-inventory.md`.

## Running the checks

The checks are bundled in `scripts/` (Python 3.11+, standard library only; PyYAML only if you feed YAML).

```bash
python3 scripts/aidlc_check.py list                      # all commands and their input keys
python3 scripts/aidlc_check.py <command> input.json      # prints JSON; '-' reads stdin
```

Worked inputs for this skill's commands are in `assets/examples/`; copy one and edit it rather than writing input from scratch. The checks are deterministic: they decide *whether a record is complete, bound and consistent*. Judgement about whether a design is *right* stays with the people named in the record, so always present the findings with your own explanation, not as a verdict on their own.

Commands used by this skill:
- `raci`: see `assets/examples/raci.json`
- `inventory`: see `assets/examples/inventory.json`
- `change`: see `assets/examples/change.json`
- `drift`: see `assets/examples/drift.json`

## Principles behind every check

- **Unknown means worst.** A missing tier, label, approval or answer is scored as the riskiest value, because that is what an attacker or a data error will exploit. Say this when a result surprises the user.
- **The model proposes, code disposes.** No control may depend on the model behaving well; ask "what happens if the model obeys the attacker?"
- **A claim is not evidence.** A control counts when a test shows what it catches, bound to the version that ships.
- **Synthetic data in examples.** Use the user's real data only if they have said it may be used; never paste client data into examples you keep.

## Source

Based on *Build It, Break It, Gate It: A Practical Guide to Secure AI Development* (Kuldeep Tomar, Apache 2.0), github.com/kuldeep1976/build-it-break-it-gate-it. Framework and regulatory references must be verified against current primary sources before client use; nothing here is legal advice.
