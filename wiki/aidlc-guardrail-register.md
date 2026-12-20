# Guardrail register (P5)

**Skill:** [`skills/aidlc-guardrail-register`](../skills/aidlc-guardrail-register/SKILL.md) ·
**Book:** Chapters 5 (secure LLM API foundations), 15 (Phase 5) ·
**Template:** `p5-guardrail-register`

## What it does

Takes the guardrails a team claims to have and grades each one by asking three questions: **what does it read,
who can write that, and what happens when it fails?** It then checks that every Critical harm has at least one
guardrail the team can actually rely on, and helps design missing controls with the pattern *the LLM proposes,
policy disposes*.

## Use it when

- a team lists its AI guardrails and wants to know which ones count
- someone asks whether a prompt-injection filter, or "the model is instructed not to", is enough
- LLM output feeds a decision and needs securing
- you need change control for prompts and model versions

## The three grades

| Grade | Meaning | Typical examples |
|---|---|---|
| `NOT_A_CONTROL` | A claim about the model, or anything that fails open | confidence scores, "the system prompt forbids it" |
| `CONDITIONAL` | Detects attacker content, or has no passed attack test yet | injection classifiers, keyword filters, unmeasured human approval |
| `RELIED_ON` | Reads inputs attackers cannot write, fails closed, passed its attack test k/n with k = n | row-level access checks, deterministic policy floors |

Detectors are never better than `CONDITIONAL`.

## Workflow in brief

1. Collect the claimed guardrails and the harms each is meant to stop.
2. Ask the three questions for each.
3. Grade with the `guardrails` check.
4. Confirm every Critical harm has a `RELIED_ON` control.
5. Design missing controls: strict output contracts (reject, never coerce), spotlighting untrusted text with
   per-call tags, deterministic floors from facts the model cannot write, fail closed to a human, hash-chained
   audit logs, and measuring the raw model and the full system separately.
6. Put prompts under change control: stored and hashed in the repository, author never approves their own prompt,
   exact model versions pinned.

## Worked example output

```json
{
  "grades": {
    "rls_audience_floor": "RELIED_ON",
    "injection_classifier": "CONDITIONAL",
    "model_confidence": "NOT_A_CONTROL"
  },
  "critical_harms_without_relied_on": ["HM-03"]
}
```

Reading it: only the row-level security floor counts as a real control. Harm HM-03 has nothing relied-on
protecting it, so the threat model cannot mark it mitigated.

## Deliverable

The completed register with grades, the uncovered Critical harms, and concrete control designs with their attack
tests.

[← Back to overview](Home.md)
