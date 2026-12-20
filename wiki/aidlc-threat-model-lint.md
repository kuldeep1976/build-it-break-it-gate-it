# Threat model lint (P7)

**Skill:** [`skills/aidlc-threat-model-lint`](../skills/aidlc-threat-model-lint/SKILL.md) ·
**Book:** Chapters 2 (threat landscape), 20 (threat modelling as code), 21 (red teaming) ·
**Template:** `p7-threat-model`

## What it does

Helps write an AI threat model as code and lints it before release. It starts from harms (what must never
happen), maps flows from untrusted sources to consequential sinks, ties threats to the OWASP Top 10 for Agentic
Applications (ASI01–ASI10) and the LLM Top 10, and accepts "mitigated" only when an existing test proves it.

## Use it when

- you have, or need, a threat model for an LLM app or agent
- a threat model needs checking before a release board
- you want to map attacks to the OWASP AI lists
- you need to decide whether threats are really mitigated
- you want to understand prompt injection and the wider AI threat landscape

For planning and running a red-team engagement against a live product, the book's Chapter 21 covers it; this
skill is the lint and release-gating side.

## Lint rules

| Rule | Requirement |
|---|---|
| R1 | Every Critical or High harm is reached by at least one threat |
| R3 | "Mitigated" cites tests that exist in the test suite |
| R5 | No risk acceptance on Critical harms |
| R6 | Open or partial threats on Critical harms are release blockers |
| R7 | Reviewer is not the owner |
| R8 | Every baseline ID (ASI01–ASI10 and LLM Top 10) is covered, or N/A with a reason and a re-model trigger |

Outcomes: `LINT_ERROR`, `NOT_READY` or `READY`.

## Worked example output

```json
{
  "status": "LINT_ERROR",
  "errors": ["R8 ASI03 not covered", "R8 ASI04 not covered", "…", "R8 LLM04:2026 not covered"],
  "critical_blockers": ["T2"],
  "reviewer_ok": false
}
```

Reading it: most baseline threats are neither covered nor marked N/A, threat T2 is only partially mitigated on a
Critical harm (so it blocks release), and the owner reviewed their own model.

## Workflow in brief

1. Harms first, with severity; then flows (source → sink, trusted or not) from the trust-boundary diagram.
2. Threats link harms and flows to controls and tests.
3. Cover every baseline ID, copying IDs and titles from the current OWASP pages.
4. Lint with the `threat-model` check, passing real test names as `existing_tests`.
5. Give every input to a deterministic control an integrity control.
6. Keep residual risks as passing tests that demonstrate the attack.
7. Design so that a fully compromised model still cannot reach a Critical harm.

## Deliverable

The threat model and lint output, with each finding turned into an action: write the test, add the trigger, name
the reviewer.

[← Back to overview](Home.md)
