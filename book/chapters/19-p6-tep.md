# Phase 6: The Test and Evaluation Plan as Code

**Learning objective.** Turn testing into a computed release decision: an approved plan, tier floors, evidence that is verified before any metric is read, and three possible outcomes.

## Why this matters

An evaluation report is a file anyone can edit. If the gate reads `p1_recall: 1.0` from an unverified file, the gate is decoration. Evidence must be bound to the bytes, the plan, the commit, the harness and a run that has not been used before.

## Core concepts

**The plan.** Criteria with thresholds, slices and methods. Tier floors (minimum cases: 20 / 50 / 200 at T1 / T2 / T3; P1-slice minimums 14 / 29 / 59; exact bounds at T2 and above) are non-lowerable. A plan may be stricter, never looser.

**Evidence chain of custody.** Every report names the pinned model, prompt and policy versions and the dataset hash. Its attestation is checked, in order, before any metric is read:

| Check | Fails when |
|---|---|
| A1 signature | not signed, or signed with an untrusted key |
| A2 role | signed by a developer, not the CI evaluator identity |
| A3 subject | report bytes differ from what was signed |
| A4 plan | produced under a different plan |
| A5 commit | for a different commit |
| A6 harness | the evaluation code changed since signing |
| A7 run id | replayed |

**Three outcomes.** GO; CONDITIONAL GO with a time-boxed risk acceptance (never on the P1 slice); NO GO. Mock evidence is accepted only in practice mode, which can never return GO (PRACTICE_PASS).

**Every attempt is ledgered,** green or red, so optional stopping is visible (Chapter 18).

## Practical demonstration

`code/aidlc/evidence.py` uses HMAC for a stdlib-only lab. Production uses asymmetric or keyless signing so the checker never holds a signing key.

```python
# NO_GO, and read_metric is never called
decide(att, key, tampered_report, ...)
```

## Security, privacy and governance

- The signing key lives in an isolated CI job (KMS/HSM or keyless OIDC), never in the repository.
- The harness digest makes "change the scorer, keep the old green report" impossible.
- ISO/IEC 42001 A.6.2.4 (verification and validation) and NIST AI RMF MEASURE 2.x are the usual anchors.

**Running example.** SYS-01A's plan names golden set v2 by hash, requires three repeats, a Clopper-Pearson lower bound of at least 0.80 on P1 recall and zero severe misses. A report from a developer laptop fails A2 even when its numbers are perfect.

## Enterprise use case

Ask an AI team for their last release's evaluation evidence and run the A1–A7 questions against it. Most teams can produce a dashboard screenshot; few can bind it to a commit.

## Key takeaways

- Verify the evidence, then read the number.
- Plans may tighten the tier floors, never loosen them.
- Mock evidence can practise the gate but never pass it.

## Practical questions

1. Change one byte of the report in the test and predict the finding. Then change the run id to one already used.
2. Why is "signed by the CI evaluator role" a separate check from "signature valid"?
3. Write the criteria for a T2 plan for a system you know: slices, thresholds, method, repeats.
4. What would you accept as a CONDITIONAL GO, and what would you never accept?
