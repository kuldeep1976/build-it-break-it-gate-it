---
name: aidlc-threat-model-lint
description: "Write and lint an AI threat model as code (Phase 7): harms first with severity, flows classified by trust, threats mapped to the current OWASP Top 10 for Agentic Applications (ASI01-ASI10) and LLM Top 10, 'mitigated' only when an existing test proves it, N/A only with a reason and machine-readable re-model trigger, input integrity for deterministic controls, residuals kept as passing tests, and an independent reviewer, producing LINT_ERROR, NOT_READY or READY. Use when someone has or needs an AI/LLM/agent threat model, asks to check one, map attacks to OWASP AI lists, decide whether threats are really mitigated, or understand prompt injection and the AI threat landscape. For planning and running a red-team engagement against a live AI product, use the ai-app-threat-model-redteam skill; this skill is the lint and release-gating side."
license: Apache-2.0
---

# Threat modelling as code (Phase 7)

## Workflow

1. **Harms first** (what must never happen, with severity), then **flows** (source → sink, data, trusted?), especially untrusted sources into consequential sinks. Build flows from the trust-boundary diagram and a "content becomes control" inventory: every text source, who can write it, and whether it reaches a tool or decision.
2. **Threats** link harms and flows to controls and tests. Families: direct and indirect prompt injection, jailbreaks, tool misuse, excessive agency, data/context poisoning, sensitive-data disclosure, supply chain, human-agent trust exploitation.
3. **Baseline coverage.** Every ASI01–ASI10 ID covered by a threat or marked N/A with a reason and a re-model trigger (`exec`, `mcp`, `multi_agent`, `memory`). Copy IDs and titles from the current OWASP pages and print titles next to IDs; IDs move between editions.
4. **Lint with `threat-model`.** R1 every Critical/High harm reached; R3 "mitigated" cites existing tests; R5 no risk acceptance on Critical harms; R6 open/partial threats on Critical harms are blockers; R7 reviewer ≠ owner; R8 baseline coverage. Pass the real test names collected from the test suite as `existing_tests`.
5. **Input integrity.** For each deterministic control, give every input an integrity control; a single-source fact may raise a floor, never lower it; "two tools agree" may be one lineage.
6. **Residuals** stay as passing tests that demonstrate the attack, so a claimed fix must change a test.
7. **Obedient-model standard.** Design so that a fully compromised model still cannot reach a Critical harm; detectors are monitoring signals, not containment.

## Deliverable

The threat model (`assets/templates/p7-threat-model.md`) and lint output, with each finding turned into an action (write the test, add the trigger, name the reviewer). Hand red-team execution to `ai-app-threat-model-redteam` and feed its findings back here.

## Running the checks

The checks are bundled in `scripts/` (Python 3.11+, standard library only; PyYAML only if you feed YAML).

```bash
python3 scripts/aidlc_check.py list                      # all commands and their input keys
python3 scripts/aidlc_check.py <command> input.json      # prints JSON; '-' reads stdin
```

Worked inputs for this skill's commands are in `assets/examples/`; copy one and edit it rather than writing input from scratch. The checks are deterministic: they decide *whether a record is complete, bound and consistent*. Judgement about whether a design is *right* stays with the people named in the record, so always present the findings with your own explanation, not as a verdict on their own.

Commands used by this skill:
- `threat-model`: see `assets/examples/threat-model.json`

## Principles behind every check

- **Unknown means worst.** A missing tier, label, approval or answer is scored as the riskiest value, because that is what an attacker or a data error will exploit. Say this when a result surprises the user.
- **The model proposes, code disposes.** No control may depend on the model behaving well; ask "what happens if the model obeys the attacker?"
- **A claim is not evidence.** A control counts when a test shows what it catches, bound to the version that ships.
- **Synthetic data in examples.** Use the user's real data only if they have said it may be used; never paste client data into examples you keep.

## Source

Based on *Build It, Break It, Gate It: A Practical Guide to Secure AI Development* (Kuldeep Tomar, Apache 2.0), github.com/kuldeep1976/build-it-break-it-gate-it. Framework and regulatory references must be verified against current primary sources before client use; nothing here is legal advice.
