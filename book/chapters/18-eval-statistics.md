# Statistics for Security Gates

**Learning objective.** Decide a pass with a confidence bound instead of a point estimate, size the critical slice from the threshold you must demonstrate, treat repeats correctly, and compare versions with a paired test. By the end of the chapter you should be able to explain to a board member, in two sentences, why "100% in testing" can be insufficient evidence, and to an engineer exactly how many cases they need.

**Before you start.** Read Chapter 16. You need no statistics background beyond percentages; the ideas are built up from coin-flip intuition. Everything runs offline with the standard library.

**What you will build.** A gate that computes the one-sided Clopper–Pearson lower bound for k successes in n cases and returns PASS, INSUFFICIENT\_EVIDENCE or FAIL; a sample-size calculator for zero and one tolerated failure; a worst-of-k treatment of repeats; and an exact McNemar test for regressions between versions.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapter 16.

1. Why point estimates mislead at small n
2. Confidence bounds, from intuition to Clopper–Pearson
3. How many cases: the zero-failure rule
4. Three outcomes, not two
5. Repeats measure stability, not sample size
6. Paired comparisons with McNemar
7. Optional stopping: why rerun-until-green is a threat
8. Hands-on: nine of nine, sample sizes, repeats, a regression test
:::

::: keyterms
- **Point estimate**: the observed rate, k/n.
- **Confidence bound**: a value the true rate is above (lower bound) with stated confidence, given the data.
- **Clopper–Pearson**: an exact method for binomial confidence bounds; conservative and valid at every n.
- **α (alpha)**: the accepted error rate of the bound; 0.05 means 95% confidence.
- **Zero-failure n**: the number of cases that must all pass to show a rate above a threshold.
- **Worst-of-k**: a case passes only if all k repeats pass.
- **Paired test**: comparing two versions on the same cases, using only the cases where they disagree.
- **Optional stopping**: running a test repeatedly until it passes, which inflates false passes.
:::

::: realworld
**A model that performed worse outside the vendor's own numbers.** The Epic Sepsis Model is a proprietary tool embedded in a widely used electronic health record system to warn clinicians of sepsis. Epic's documentation reported an area under the curve (AUC, a measure of how well a model separates cases from non-cases) of 0.76 to 0.83. In June 2021, Andrew Wong and colleagues at Michigan Medicine published an external validation in *JAMA Internal Medicine*, covering 27,697 patients and 38,455 hospitalisations. They found an AUC of 0.63. At the alert threshold, the model identified only 33% of sepsis cases, missing 1,709 patients (67%), while generating alerts for 18% of all hospitalisations. An accompanying editorial was titled "The Epic Sepsis Model Falls Short: The Importance of External Validation".

Performance numbers depend on whose data, how many cases and how they were counted. Before trusting a number, ask for k, n, the population and the confidence bound, and test it on your own data.

*Source: Wong et al., "External Validation of a Widely Implemented Proprietary Sepsis Prediction Model in Hospitalized Patients", JAMA Internal Medicine 2021;181(8) (pmc.ncbi.nlm.nih.gov/articles/PMC8218233). Checked 20 December 2026.*
:::

## Why this matters

"9 out of 9 P1 cases correct" sounds like 100%. But imagine a system whose true P1 recall is only 75%. The chance it gets nine in a row right is 0.75⁹, about 7.5%. Not likely, but far from impossible: run a few such evaluations and you will see "9/9" from a system that misses one critical finding in four.

The honest statement from 9/9 is: *we are 95% confident the true recall is above 0.717*. That set therefore **cannot** demonstrate an 80% recall requirement, even if the model is perfect. Gates built on point estimates pass systems that have not been shown to be safe, and the smaller the test, the more often they do.

This chapter gives you four tools that fix that: lower bounds, sample sizes, worst-of-k repeats and paired comparisons.

## Core concepts

### From intuition to a lower bound

Treat each critical case as a coin that comes up "correct" with an unknown probability p, the true recall. You observe k correct out of n. The **one-sided lower confidence bound** answers: *what is the smallest p that could plausibly have produced a result this good?* "Plausibly" means: if p were any lower, a result at least this good would happen less than α of the time (5% for 95% confidence).

The **Clopper–Pearson** method computes that bound exactly from the binomial distribution. It is conservative (its true coverage is always at least the stated confidence) and valid at every n, including tiny ones. When all n cases pass, it has a simple form:

$$\text{lower bound} = \alpha^{1/n}$$

So for 9/9 at α = 0.05: 0.05^(1/9) ≈ 0.717.

**Why not Wilson or the normal approximation?** The Wilson interval is fine for reporting at low tiers, but its coverage can dip below nominal at small n (for example about 0.929 instead of 0.95 at n = 9 when the true rate is 0.95). The normal approximation is worse at small n and near 100%, exactly where security gates live. Require exact bounds at T2 and above.

### How many cases: the zero-failure rule

Turn the formula around: to show recall ≥ t with all n passing, you need α^(1/n) ≥ t, so n ≥ ln(α)/ln(t).

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,x=0.17cm,y=6cm]
  \draw[->,inksoft] (0,0.5) -- (64,0.5) node[right]{$n$ (all pass)};
  \draw[->,inksoft] (0,0.5) -- (0,1.02) node[above]{lower bound};
  \foreach \y in {0.6,0.7,0.8,0.9,1.0}{\draw[inksoft] (-0.6,\y) -- (0,\y) node[left,font=\sffamily\tiny]{\y};}
  \foreach \x in {10,20,30,40,50,60}{\draw[inksoft] (\x,0.5) -- (\x,0.49) node[below,font=\sffamily\tiny]{\x};}
  \draw[teal,line width=1.2pt,domain=4.5:62,samples=60] plot (\x,{0.05^(1/\x)});
  \foreach \t/\n in {0.80/14,0.90/29,0.95/59}{
    \draw[amber,dashed] (0,\t) -- (\n,\t);
    \draw[amber,dashed] (\n,0.5) -- (\n,\t);
    \fill[amber] (\n,\t) circle (0.09cm);
    \node[font=\sffamily\tiny,text=amber!80!black,anchor=south east] at (\n,\t) {$t$=\t: $n$=\n};}
  \fill[navy] (9,0.717) circle (0.08cm) node[font=\sffamily\tiny,anchor=north west,text=navy]{9/9: 0.717};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the 95% lower bound when all n cases pass, plotted against n. The curve rises steeply at first and then flattens towards 1. Dashed lines mark the thresholds: a bound of 0.80 needs 14 cases, 0.90 needs 29 cases and 0.95 needs 59 cases. A point marks 9 out of 9, whose bound is 0.717.
:::

| Threshold to show | Cases needed, zero failures | Cases needed, one failure tolerated |
|---|---|---|
| 0.80 | 14 | 22 |
| 0.90 | 29 | 46 |
| 0.95 | 59 | 93 |

**Size the critical slice from the threshold, not from what is convenient.** If the requirement is 0.90, a 20-case P1 slice cannot pass it, however good the model; you have designed an evaluation that can only say INSUFFICIENT\_EVIDENCE or FAIL.

### Three outcomes, not two

| Point estimate | Lower bound | Outcome | Meaning |
|---|---|---|---|
| ≥ threshold | ≥ threshold | **PASS** | Demonstrated |
| ≥ threshold | < threshold | **INSUFFICIENT\_EVIDENCE** | Looks good; not enough cases to show it. Add cases. |
| < threshold | — | **FAIL** | The data argue against the requirement |

INSUFFICIENT\_EVIDENCE is not a soft pass. It means the evaluation was too small to support the decision, and the fix is more cases, not a signature.

### Repeats measure stability, not sample size

Outputs are samples (Chapter 1), so each case should be run several times. But **n is the number of cases, not the number of runs**. Running 10 cases three times does not give n = 30: the repeats of one case are not independent evidence about the system, because they share the same input.

Use repeats for what they measure, **stability**:

- a case **passes only if every repeat passes** (worst-of-k);
- report the share of **flaky** cases (some repeats pass, some fail) separately;
- a flaky critical case is a finding in its own right: in production it will sometimes fail.

### Paired comparisons with McNemar

When comparing version B with version A on the **same** cases, most cases give the same result for both. The information is in the **discordant pairs**:

- b = cases A passed and B fails (regressions);
- c = cases A failed and B passes (fixes).

If B were no worse than A, each discordant case would be equally likely to fall either way. The **exact McNemar** test asks how surprising b regressions out of b + c are under that assumption. A small p-value means B is genuinely worse.

Two rules apply in security gates:

- **On the critical slice, regression tolerance is zero.** Any P1 case that passed before and fails now blocks, whatever the p-value.
- Statistics never override a hard rule: a severe miss blocks even inside the confidence interval.

### Optional stopping

Run a flaky evaluation enough times and it will eventually pass. If only the passing run is reported, the gate's real false-pass rate is far higher than α. This is **optional stopping**, and it is a threat, not a statistical nicety: a team under deadline pressure, or an attacker with access to CI, can rerun until green.

The fix is procedural: **every attempt is counted and recorded**, green or red, and the gate decides on the pre-registered run, not the best one (Chapter 19's ledger).

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx] (d) at (0,0) {$k$ of $n$ critical cases\\\tiny worst-of-$k$ repeats};
  \node[bx] (pt) at (3.4,0) {point $\geq t$?};
  \node[bx] (lb) at (6.6,0) {lower bound $\geq t$?};
  \node[ok] (pass) at (9.8,0.8) {PASS};
  \node[hl] (ins) at (9.8,-0.8) {INSUFFICIENT\\EVIDENCE: add cases};
  \node[dk] (fail) at (3.4,-1.6) {FAIL};
  \draw[ar] (d) -- (pt); \draw[ar] (pt) -- node[lb]{yes} (lb);
  \draw[ar] (pt) -- node[lb]{no} (fail);
  \draw[ar] (lb) -- node[lb]{yes} (pass); \draw[ar] (lb) -- node[lb]{no} (ins);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the three-outcome gate. Starting from k successes in n critical cases, with repeats scored worst-of-k: if the point estimate is below the threshold, the result is FAIL. If the point estimate meets the threshold but the lower bound does not, the result is INSUFFICIENT EVIDENCE and more cases are needed. If the lower bound meets the threshold, the result is PASS.
:::

::: tryit
Without a calculator: a vendor reports "20 out of 20 correct". Using the zero-failure table, which thresholds can that result demonstrate, and which can it not?
:::

## Practical demonstration

### Step 1: What nine out of nine shows

```python
from solutions import ch18
ch18.q4_nine_of_nine()
# {'lower_bound': 0.717, 'gate_0.80': 'INSUFFICIENT_EVIDENCE', 'needed_for_0.80': 14}
```

### Step 2: How many cases you need

```python
ch18.q1_sizes(0.90)
# {'zero_failures': 29, 'one_failure': 46, 'one_failure_bound': 0.901}
ch18.q1_sizes(0.80)
# {'zero_failures': 14, 'one_failure': 22, 'one_failure_bound': 0.802}
```

### Step 3: Repeats are not cases

```python
results = {f"c{i}": [True, True, True] for i in range(9)} | {"c9": [True, False, True]}
ch18.q2_repeats(results)
# {'n': 10, 'passed': 9, 'flaky': 1, 'wrong_n_if_pooled': 30}
```

### Step 4: Is version B a regression?

Version B fixes six cases and breaks one non-critical case compared with version A:

```python
ch18.q3_mcnemar()
# 0.992
```

A p-value of 0.992 is no evidence of regression; B is very likely better. The one broken case still deserves a look, and had it been a P1, it would block regardless.

### The statistics, annotated

From `code/aidlc/stats.py`.

```python
def cp_lower(k: int, n: int, alpha: float = 0.05) -> float:
    if not 0 <= k <= n or n == 0:
        raise ValueError("need 0 <= k <= n and n > 0")
    if k == 0:
        return 0.0
    if k == n:
        return alpha ** (1.0 / n)                                              # (1)
    lo, hi = 0.0, k / n
    for _ in range(100):                                                       # (2)
        mid = (lo + hi) / 2
        if 1 - _binom_cdf(k - 1, n, mid) < alpha:
            lo = mid
        else:
            hi = mid
    return lo

def zero_failure_n(threshold: float, alpha: float = 0.05) -> int:
    n = 1
    while alpha ** (1.0 / n) < threshold:                                      # (3)
        n += 1
    return n

def mcnemar_regression_p(b: int, c: int) -> float:
    m = b + c
    if m == 0:
        return 1.0
    return sum(math.comb(m, i) for i in range(b, m + 1)) / 2 ** m              # (4)

def gate(k: int, n: int, threshold: float, alpha: float = 0.05) -> dict:
    lb = cp_lower(k, n, alpha)
    verdict = "PASS" if lb >= threshold else (
        "INSUFFICIENT_EVIDENCE" if k / n >= threshold else "FAIL")            # (5)
    return {"point": k / n, "lower_bound": round(lb, 4),
            "threshold": threshold, "verdict": verdict}
```

1. All-pass has a closed form: α^(1/n).
2. Otherwise, bisection finds the p at which observing k or more successes has probability exactly α. One hundred halvings give far more precision than any gate needs, using only the standard library. The tests check it against SciPy's beta quantile when SciPy is installed.
3. The zero-failure sample size: the smallest n whose all-pass bound reaches the threshold.
4. Exact one-sided McNemar: under "no change", each of the m discordant cases is a fair coin; this is the probability of b or more regressions.
5. Three outcomes, with INSUFFICIENT\_EVIDENCE distinct from FAIL.

::: troubleshoot
- **`ValueError: need 0 <= k <= n and n > 0`**: you passed counts the wrong way round, or an empty slice.
- **Your bound differs slightly from an online calculator**: check it is one-sided (this chapter) and not two-sided (which uses α/2 in each tail).
- **The gate says INSUFFICIENT\_EVIDENCE at 100%**: intended; your slice is smaller than the zero-failure n for the threshold.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Gating on the point estimate | Small samples pass unsafe systems | Gate on the one-sided lower bound |
| Choosing the critical-slice size by convenience | The evaluation cannot demonstrate the requirement | Size from the threshold: 14 / 29 / 59 |
| Pooling repeats into n | Inflates n; overstates confidence | n is cases; worst-of-k; report flakiness |
| Comparing versions with two independent rates | Ignores pairing; low power | Exact McNemar on discordant pairs |
| Treating INSUFFICIENT\_EVIDENCE as a pass | Undemonstrated claims ship | Add cases; never sign it away |
| Rerunning until green | False-pass rate balloons | Count and record every attempt |
| Letting statistics override hard rules | A severe miss "within the interval" ships | Hard rules first, statistics second |

## Security, privacy and governance

- **Statistics never override a hard rule**: a severe miss blocks even inside the confidence interval, and any P1 regression blocks.
- **Put the tier floors in the approved test plan** (minimum cases, method, repeats, α), where plans may be stricter but never looser (Chapter 19).
- **External validation.** Re-run vendor claims on your own golden set before relying on them; the Epic case shows how much numbers can move between populations.
- **Frameworks.** NIST AI RMF MEASURE 2 asks for evaluation with documented methods and uncertainty; a stated α, method and n meet that directly (Chapter 29).

**Running example.** SYS-01A's requirement is P1 recall ≥ 0.90 at T2. The first golden set had 14 P1 cases and every one passed: the gate returned INSUFFICIENT\_EVIDENCE (bound 0.807). The team added 15 P1 cases drawn from last year's incidents; with 29 of 29 passing, the bound is 0.902 and the gate returns PASS. Each case runs three times; one case flipped once in three, so it is reported as flaky and investigated before release.

::: foryou
**CISO or DPO:** ask for every AI performance claim as k out of n with a lower bound and the threshold it was tested against; "100% in testing" with small n is not evidence. **Security architect:** write the thresholds, α, method and minimum n into the test plan template, so teams cannot choose them after seeing results. **Engineer:** size the critical slice before you build it, score repeats worst-of-k, and never pool repeats into n. **Auditor:** recompute the bound from k and n, check the slice size against the threshold, and ask for the ledger of all evaluation attempts.
:::

## Enterprise use case

**The four-question vendor statistics pack.** Send every AI vendor four questions:

1. What is the critical-slice result as k out of n, with a one-sided lower bound and its method?
2. Were repeats pooled into n, or scored worst-of-k?
3. When you compared versions, was the comparison paired, and what were b and c?
4. How many evaluation runs came before the one you reported?

Most vendors can answer the first with some effort. Answers to the fourth are the most revealing.

## Key takeaways

- Small samples cannot prove high reliability: 9/9 demonstrates only about 0.72.
- Gate on the one-sided exact lower bound, never on the point estimate.
- Size the critical slice from the threshold: 14, 29 and 59 cases for 0.80, 0.90 and 0.95.
- Three outcomes: PASS, INSUFFICIENT\_EVIDENCE, FAIL.
- n is cases; repeats measure stability, scored worst-of-k.
- Compare versions paired; zero regression tolerance on the critical slice; count every attempt.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch18.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Your T2 requirement is P1 recall ≥ 0.90. How many P1 cases do you need with zero failures? With one tolerated failure?
2. **[E, 10 min]** A vendor ran 10 cases three times each and reports n = 30. What is wrong? Score their results correctly with `q2_repeats`.
3. **[E, 10 min]** Version B fixes 6 cases and breaks 1 non-P1 case compared with version A. Compute the McNemar regression p-value. Is B a regression?
4. **[C, 10 min]** Explain to a non-statistician board member why "100% in testing" can be insufficient evidence.
5. **[E, 10 min]** Use `gate` to find the smallest all-pass slice that returns PASS at 0.95. What does that mean for T3 systems?
6. **[P, 20 min]** Take one AI performance claim from a vendor or a past project. Convert it to k out of n and compute the lower bound. Does it support the decision it was used for?

## Further reading

_All links checked on 20 December 2026._

- Wong et al., "External Validation of a Widely Implemented Proprietary Sepsis Prediction Model in Hospitalized Patients", *JAMA Internal Medicine*, 2021 (pmc.ncbi.nlm.nih.gov/articles/PMC8218233).
- Clopper, C. J. and Pearson, E. S., "The use of confidence or fiducial limits illustrated in the case of the binomial", *Biometrika*, 1934.
- Brown, Cai and DasGupta, "Interval Estimation for a Binomial Proportion", *Statistical Science*, 2001.
- Miller, E., "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations", Anthropic, 2024 (arxiv.org/abs/2411.00640).
