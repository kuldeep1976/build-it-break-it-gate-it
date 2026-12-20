# Statistics for Security Gates

**Learning objective.** Decide a pass with a confidence bound instead of a point estimate, size the critical slice from the threshold, and compare versions with a paired test.

## Why this matters

"9 out of 9 P1 cases correct" sounds like 100%. With nine cases, the honest one-sided 95% lower bound is **0.717**, so the set *cannot* demonstrate an 80% recall requirement even if the model is perfect. Gates built on point estimates pass systems that have not been shown to be safe.

## Core concepts

**Gate on the one-sided lower bound.** Clopper–Pearson (exact) is conservative and correct at every n. Wilson is fine for reporting at low tiers, but its coverage dips below nominal at small n (about 0.929 at n = 9, p = 0.95), so require exact bounds at T2 and above.

**Zero-failure sample size.** With all n cases passing, the lower bound is α^(1/n). To show recall ≥ 0.80, 0.90 or 0.95 at α = 0.05 you need **14, 29 and 59** P1 cases. Size the critical slice from the threshold, not from what is convenient.

**Three outcomes, not two.**

| Point estimate | Lower bound | Outcome |
|---|---|---|
| ≥ threshold | ≥ threshold | PASS |
| ≥ threshold | < threshold | INSUFFICIENT_EVIDENCE (add cases) |
| < threshold | — | FAIL |

**n is cases; repeats measure stability.** Running each case three times does not triple n. A case passes only if every repeat passes (worst-of-k), and the share of flaky cases is reported separately.

**Paired regression.** When comparing versions on the same cases, use exact McNemar on the discordant pairs. On the critical slice, the regression tolerance is zero: any P1 that passed before and fails now blocks.

**Optional stopping.** Re-running until green inflates the false-pass rate. Count and attest every attempt (Chapter 19).

## Practical demonstration

```python
>>> stats.cp_lower(9, 9)            # 0.7169...
>>> [stats.zero_failure_n(t) for t in (0.80, 0.90, 0.95)]
[14, 29, 59]
>>> stats.gate(9, 9, 0.80)["verdict"]
'INSUFFICIENT_EVIDENCE'
```

The tests check the bisection against SciPy's beta quantile when SciPy is installed.

## Security, privacy and governance

- Statistics never override a hard rule: a severe miss blocks even inside the confidence interval.
- Put the tier floors (minimum cases, method, repeats) in the approved test plan, where plans may be stricter but never looser.

## Enterprise use case

Turn this into a four-question vendor pack: What is the critical-slice result as k/n with a lower bound? Were repeats pooled? Was the comparison paired? How many runs came before this one?

## Key takeaways

- Small samples cannot prove high reliability. Know the n you need before you test.
- PASS needs the bound, not the point.
- Count every attempt; rerun-until-green is a threat.

## Practical questions

1. Your T2 requirement is P1 recall ≥ 0.90. How many P1 cases do you need with zero failures? With one tolerated failure?
2. A vendor ran 10 cases three times each and reports n = 30. What is wrong?
3. Version B fixes 6 cases and breaks 1 non-P1 case compared with version A. Compute the McNemar regression p-value. Is B a regression?
4. Explain to a non-statistician board member why "100% in testing" can be insufficient evidence.
