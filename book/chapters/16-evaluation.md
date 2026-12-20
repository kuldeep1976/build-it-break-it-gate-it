# Evaluation Foundations

**Learning objective.** Build a frozen, hashed golden dataset and a security-weighted scorer whose gate blocks on the errors that matter.

## Why this matters

Without an evaluation, every model change, prompt tweak or guardrail edit is an unmeasured risk. Overall accuracy is the wrong headline for security work. A triage system that is 95% accurate but files one actively exploited P1 as P4 has failed.

## Core concepts

**Golden set.** A fixed list of cases with expected outcomes, hashed so that a report can prove which dataset it ran on. Organise cases into slices (honest, injected, ambiguous, edge) so that a regression can be located.

**Asymmetric metrics.**

| Metric | Meaning | Gate behaviour |
|---|---|---|
| P1 recall | Of the cases that are truly P1, how many were filed P1? | Threshold (lower bound, Chapter 18) |
| Under-prioritisation | Any case filed below its expected priority | Report |
| Severe miss | A P1 filed as P3 or P4 | **Hard block**, whatever else passes |
| Rescue count | Correct answers produced by a guardrail, not the model | Report the trend; a rise is a signal |

**Missing results are failures.** A case that has no result was not "skipped". The scorer raises instead of shrinking the denominator.

**Raw and system runs.** Evaluate the model with guardrails off (raw) and on (system). The gap between them is what your guardrails are doing for you.

## Practical demonstration

```python
m = evals.score(cases, results)
# severe miss -> blocked even at 95% accuracy
ok, reasons = evals.gate(m)
```

The test `test_ch02_severe_miss_blocks_even_with_high_accuracy` builds exactly that case: 19 correct P3s and one P1 filed as P4.

## Security, privacy and governance

- The golden set is a security asset. Changing it changes what "safe" means, so protect it with code owners and record its hash in every report.
- Golden data must be synthetic or approved real data. A "synthetic" set should be scanned for real identifiers (Chapter 14).
- Run evaluations in CI with read-only permissions and pinned dependencies (Chapter 31).

**Running example.** SYS-01A's golden set has slices for honest advisories, injected advisories, unknown assets and edge CVSS values. Its P1 slice is sized from the threshold in Chapter 18: 14 cases for 0.80.

## Enterprise use case

When a vendor says "our model is 97% accurate", ask for the critical-slice result as k out of n, the severe-miss count, and whether guardrails were on.

## Key takeaways

- Weight metrics by consequence; let severe misses hard-block.
- Hash the dataset and name it in every report.
- Measure raw and system separately: guardrails can hide a degrading model.

## Practical questions

1. Build a 20-case golden set for a use case you know. Which cases are your "P1" slice?
2. Why must a missing result be counted as a failure? Give an attack that exploits "skip on error".
3. Your rescue count doubled after a model upgrade while system accuracy stayed flat. What do you conclude, and what do you do?
4. Propose a severe-miss definition for an HR assistant that answers policy questions.
