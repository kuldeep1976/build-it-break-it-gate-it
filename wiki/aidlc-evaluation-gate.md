# Evaluation gate (P6)

**Skill:** [`skills/aidlc-evaluation-gate`](../skills/aidlc-evaluation-gate/SKILL.md) ·
**Book:** Chapters 16 (evaluation), 17 (LLM-as-judge), 18 (statistics), 19 (Phase 6) ·
**Template:** `p6-test-evaluation-plan`

## What it does

Designs AI evaluations and decides whether the results are strong enough to gate a release. Instead of trusting a
headline accuracy figure, it gates on a **one-sided 95% lower bound**, weights the critical slice of cases most
heavily, treats severe misses as hard blocks, and checks that the evidence itself is trustworthy.

## Use it when

- you need to test or evaluate an LLM app or agent
- a vendor quotes an accuracy figure and you want to know what it supports
- you need to know how many test cases are enough
- you want to know whether a model upgrade is a regression
- you plan to use an LLM as a judge
- evaluation evidence has to stand up to an audit

## Key numbers

To show a pass rate of at least 0.80, 0.90 or 0.95 with no failures allowed, the critical slice needs **14, 29 or
59 cases**. A smaller slice can only return `INSUFFICIENT_EVIDENCE`.

## The checks

| Command | Input | Output |
|---|---|---|
| `sample-size` | threshold | cases needed with zero failures |
| `eval-score` | cases, results, threshold | security-weighted metrics, critical-slice gate, hard blocks, outcome |
| `stats-gate` | k passes out of n, threshold | point estimate, Clopper-Pearson lower bound, verdict |
| `mcnemar` | b (passed before, fails now), c (the reverse) | paired regression p-value |

**Worked examples:**

```json
// stats-gate: 9 of 9 passed, threshold 0.80
{ "point": 1.0, "lower_bound": 0.7169, "threshold": 0.8, "verdict": "INSUFFICIENT_EVIDENCE" }

// sample-size: threshold 0.90
{ "zero_failures": 29 }

// eval-score: 14 critical cases, all caught, one rescued by a guardrail
{ "p1_gate": { "lower_bound": 0.8074, "threshold": 0.8, "verdict": "PASS" }, "outcome": "PASS" }
```

Reading them: a perfect 9/9 is still not enough evidence for 0.80, because the lower bound is only 0.72. With 14
critical cases all passing, the bound clears 0.80. In the `mcnemar` example (1 case got worse, 6 got better) the
p-value of 0.99 shows no overall regression, but the single case that got worse would still block the release if
it is in the critical slice.

## Workflow in brief

1. Build a frozen, hashed golden set with slices (honest, injected, ambiguous, edge, critical).
2. Size the critical slice from the threshold.
3. Score raw (guardrails off) and full-system runs; watch the guardrail rescue count.
4. Gate on the lower bound; repeats measure stability (worst of k), not extra cases.
5. Compare versions with paired tests.
6. If using an LLM judge: code checks first, judge returns evidence not verdicts, different pinned model,
   calibrated against human labels.
7. Approve the plan before running; verify evidence (signature, commit, harness digest, unused run ID) before
   reading any metric; ledger every attempt.

## Deliverable

The test and evaluation plan, slice sizes, gate outcomes with bounds, regression verdicts and evidence findings.
For vendor claims: k of n with a bound, and what it does and does not support.

[← Back to overview](Home.md)
