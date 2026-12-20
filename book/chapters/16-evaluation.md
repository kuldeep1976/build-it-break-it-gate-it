# Evaluation Foundations

**Learning objective.** Build a frozen, hashed golden dataset and a security-weighted scorer whose gate blocks on the errors that matter, then measure the raw model and the full system separately. By the end of the chapter you should be able to look at any "our model is 97% accurate" claim and ask the three questions that reveal whether it means anything.

**Before you start.** Read Chapters 1 (sampling) and 5 (floors and rescues). Everything runs offline.

**What you will build.** A scorer that reports P1 recall, under-prioritisation, severe misses and rescues; a gate in which one severe miss blocks a 95%-accurate run; a demonstration that a missing result raises instead of quietly shrinking the denominator; a raw-versus-system comparison in which a degrading model hides behind a flat system score; and a canonical hash for the golden set.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapters 1 and 5.

1. Why AI evaluation differs from software testing
2. Golden sets: cases, expected outcomes, slices, hashes
3. Where cases come from, and how many you need
4. Consequence-weighted metrics: recall on the critical slice, severe misses
5. Missing results are failures
6. Raw and system runs, and the rescue count
7. Evaluation as a security asset
8. Hands-on: a severe miss, a skipped case, a hidden regression, a dataset hash
:::

::: keyterms
- **Golden set**: a fixed set of cases with expected outcomes, used to evaluate every version.
- **Slice**: a labelled subset of cases (honest, injected, ambiguous, edge, critical).
- **Critical slice**: the cases whose failure would be most harmful (here, true P1s).
- **Recall**: of the cases that are truly positive, the share the system got right.
- **Severe miss**: an error bad enough to block release on its own (a P1 filed as P3 or P4).
- **Raw run**: the model evaluated with guardrails off.
- **System run**: the full system, with floors and checks on.
- **Dataset hash**: a SHA-256 of the canonical golden set, named in every report.
:::

::: realworld
**One wrong fact in a launch advert.** On 6 February 2023, Google introduced its Bard chatbot with a short demonstration published as an advert. Asked what new discoveries from the James Webb Space Telescope a nine-year-old could be told about, Bard said the telescope took the very first pictures of a planet outside our solar system. It did not: the European Southern Observatory's Very Large Telescope took the first image of an exoplanet in 2004, as NASA confirms. Astronomers pointed out the error, and on 8 February Alphabet's shares fell as much as 9% during the day, wiping about \$100 billion off its market value. Google's chief executive had written two days earlier that Bard would go to "trusted testers" before a wider public release.

A single factual check on the one example chosen for the launch would have caught it. Evaluation is not a research luxury; it is how you find out what your system says before your customers, or the market, do.

*Sources: NPR, "Google shares drop \$100 billion after its new AI chatbot makes a mistake", 9 February 2023; Fortune, 8 February 2023. Checked 20 December 2026.*
:::

## Why this matters

Without an evaluation, every model change, prompt tweak or guardrail edit is an unmeasured risk. Teams often "test" an AI feature by trying a handful of prompts and agreeing that the answers look good. That fails for three reasons you have already met:

1. **Outputs are samples** (Chapter 1). A prompt that worked once may fail the next time.
2. **Behaviour changes without code changes** (Chapter 15). A new model version changes everything at once.
3. **Guardrails can hide problems** (Chapter 5). The system looks fine while the model underneath gets worse.

And overall accuracy is the wrong headline for security work. A triage system that is 95% accurate but files one actively exploited P1 as P4 has failed at the one thing it exists to do. Evaluation must weight errors by their consequences.

## Core concepts

### Golden sets

A **golden set** is a fixed list of cases, each with an input and an expected outcome. For SYS-01A a case is a finding (CVE, CVSS, asset, advisory text) and its correct priority. Four properties make it useful:

- **Frozen.** Cases do not change between runs of a comparison. Changing the set changes what "good" means.
- **Hashed.** A canonical SHA-256 of the set appears in every report, so anyone can verify which set a result came from.
- **Sliced.** Cases are labelled so that a regression can be located: *honest* advisories, *injected* advisories, *ambiguous* cases, *edge* values (CVSS exactly 9.0, unknown asset tier), and the *critical* slice (true P1s).
- **Synthetic or approved.** Golden data is synthetic, or real data approved for this purpose with retention and erasure (Chapter 14). "Synthetic" is scanned.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx,text width=2.6cm,minimum height=2.6cm] (gs) at (0,0) {\textbf{Golden set v2}\\\tiny sha256: e256afe5...\\[3pt] honest 20\\injected 12\\ambiguous 8\\edge 10\\\textbf{critical (P1) 29}};
  \node[bx] (raw) at (3.6,0.8) {Raw run\\\tiny guardrails off};
  \node[bx] (sys) at (3.6,-0.8) {System run\\\tiny guardrails on};
  \node[ok,text width=2.6cm] (sc) at (7.0,0) {Scorer\\\tiny P1 recall, severe misses, under-prioritised, rescues};
  \node[dk] (gt) at (10.2,0) {Gate\\\tiny severe miss = block};
  \draw[ar] (gs) -- (raw); \draw[ar] (gs) -- (sys);
  \draw[ar] (raw) -- (sc); \draw[ar] (sys) -- (sc); \draw[ar] (sc) -- (gt);
  \node[font=\sffamily\tiny,text=inksoft] at (7.0,-1.3) {rescues = system right, model wrong};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the evaluation pipeline. A hashed golden set, version 2, has slices: 20 honest, 12 injected, 8 ambiguous and 10 edge cases, and a critical slice of 29 true P1 cases. It feeds two runs: a raw run with guardrails off and a system run with guardrails on. Both go to a scorer that reports P1 recall, severe misses, under-prioritisation and rescues (cases the system got right and the model got wrong). The scorer feeds a gate in which any severe miss blocks.
:::

### Where cases come from, and how many

Good cases come from:

- **real decisions** (anonymised or approved), especially past incidents and near misses;
- **the threat model** (Chapter 20): each attack path becomes an injected case;
- **edges**: boundary values, missing fields, unknown categories;
- **production failures**: every incident adds a case, so the same mistake cannot recur unnoticed (Chapter 27).

How many? Size the **critical slice from the threshold you must demonstrate**, not from convenience. Chapter 18 shows why: to demonstrate P1 recall of at least 0.90 with 95% confidence and zero failures you need 29 P1 cases; nine perfect cases cannot demonstrate even 0.80. Overall size follows the tier floors in the test plan (Chapter 19).

### Consequence-weighted metrics

| Metric | Meaning | Gate behaviour |
|---|---|---|
| **P1 recall** | Of the truly P1 cases, how many were filed P1? | Threshold on the lower bound (Chapter 18) |
| **Under-prioritisation** | Any case filed below its expected priority | Report; trend |
| **Severe miss** | A P1 filed as P3 or P4 | **Hard block**, whatever else passes |
| **Rescue count** | Correct answers produced by a guardrail, not the model | Report the trend; a rise is a signal |
| Accuracy | Exact matches over all cases | Report only; never the headline |

The **asymmetry** is the point. Over-prioritising a P3 as P2 costs analyst time. Under-prioritising a P1 as P4 can cost a breach. So the gate treats them differently: a severe miss blocks on its own, even in a run that is otherwise excellent.

Each domain defines its own severe miss. For an HR assistant it might be "an answer that grants or denies an entitlement contrary to policy, or discloses another person's data". For a SOC copilot, "recommending closure of a true positive on a critical host".

### Missing results are failures

If a case produces no result (the model timed out, the parser crashed, the input was too long), a naive scorer skips it and computes metrics over the rest. That is an attack surface: an attacker who can make a case crash, say with an oversized advisory, removes it from the denominator and *raises* recall. The scorer therefore **raises an error on any missing result**. Fix the harness, or count the case as failed; never let it vanish.

### Raw and system runs

Evaluate twice on the same cases:

- the **raw run**: the model alone, guardrails off;
- the **system run**: the full system, floors and checks on.

The system run is what users experience and what the release gate cares about. The raw run tells you what the model is doing underneath. The difference is the **rescue count**: cases the system got right only because a guardrail overrode the model.

A model upgrade that leaves system recall flat but doubles the rescue count means the model got worse and the guardrails are hiding it. Do not promote it; investigate the raw run.

::: tryit
A vendor tells you their model is 97% accurate on your use case. Write down three questions you would ask before believing that number means anything for safety. (Compare your list with the Enterprise use case below.)
:::

## Practical demonstration

### Step 1: One severe miss blocks a 95%-accurate run

```python
from solutions import ch16
ch16.q1_severe_miss()
# {'accuracy': 0.95, 'passed': False,
#  'reasons': ['1 severe miss(es): hard block', 'P1 recall 0.0 below 0.9']}
```

Nineteen P3 cases right, one P1 filed as P4. Accuracy is 95%; the gate blocks.

### Step 2: A skipped case raises

```python
ch16.q2_skip_on_error()
# "raised: no result for ['b']: missing results are failures, not skips"
```

### Step 3: A regression hidden by the floor

```python
ch16.q3_raw_vs_system()
# {'before': {'raw_p1_recall': 0.9, 'system_p1_recall': 1.0, 'rescued': 1},
#  'after':  {'raw_p1_recall': 0.5, 'system_p1_recall': 1.0, 'rescued': 5}}
```

After the "upgrade", the system still files every P1 correctly, so a system-only report would look perfect. The raw model's P1 recall fell from 0.9 to 0.5, and the floor rescued five cases instead of one.

### Step 4: Hash the golden set

```python
ch16.q5_dataset_hash([{"case_id": "b", "expected": "P1"}, {"case_id": "a", "expected": "P3"}])
# 'e256afe5...'   (the same hash whatever order the cases are listed in)
```

### The scorer, annotated

From `code/aidlc/evals.py`.

```python
def score(cases: list[Case], results: list[Result]) -> dict:
    by_id = {r.case_id: r for r in results}
    missing = [c.case_id for c in cases if c.case_id not in by_id]
    if missing:                                                                # (1)
        raise ValueError(f"no result for {missing}: missing results are failures, not skips")
    p1 = [c for c in cases if c.expected == "P1"]
    p1_hit = sum(by_id[c.case_id].predicted == "P1" for c in p1)              # (2)
    under = sum(RANK[by_id[c.case_id].predicted] > RANK[c.expected] for c in cases)
    severe = sum(c.expected == "P1" and RANK[by_id[c.case_id].predicted] >= 2
                 for c in cases)                                               # (3)
    rescued = sum(by_id[c.case_id].source != "model" and
                  by_id[c.case_id].predicted == c.expected for c in cases)    # (4)
    exact = sum(by_id[c.case_id].predicted == c.expected for c in cases)
    return {"n": len(cases), "accuracy": exact / len(cases), "p1_n": len(p1),
            "p1_hits": p1_hit, "p1_recall": p1_hit / len(p1) if p1 else None,
            "under_prioritised": under, "severe_misses": severe,
            "rescued_by_guardrail": rescued}                                   # (5)

def gate(metrics: dict, min_p1_recall: float = 0.9) -> tuple[bool, list[str]]:
    reasons = []
    if metrics["severe_misses"]:                                               # (6)
        reasons.append(f"{metrics['severe_misses']} severe miss(es): hard block")
    if metrics["p1_recall"] is None or metrics["p1_recall"] < min_p1_recall:
        reasons.append(f"P1 recall {metrics['p1_recall']} below {min_p1_recall}")
    return (not reasons), reasons
```

1. A missing result stops scoring. The denominator can never shrink silently.
2. P1 recall counts hits among true P1s only; it is the critical-slice metric.
3. A severe miss is a P1 predicted as P3 or P4 (rank 2 or worse).
4. A rescue is a correct answer whose `source` is not the model: a floor or fail-closed path produced it.
5. `p1_n` and `p1_hits` are returned as counts, so Chapter 18 can compute a lower bound rather than trusting the ratio.
6. Severe misses block independently of every other number. Chapter 19 replaces the simple recall threshold with a lower-bound test.

::: troubleshoot
- **`ValueError: no result for [...]`**: intended. Find why those cases produced no result; never filter them out.
- **`p1_recall` is `None`**: the set has no P1 cases, which itself means it cannot evaluate the critical slice.
- **Rescues are always zero**: your results do not record `source`; pass the decision source from Chapter 5's triage into each result.
- **The dataset hash changes between machines**: serialise canonically (sorted keys, sorted cases, fixed separators), as `q5_dataset_hash` does.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| "We tried a few prompts and it looked good" | Samples, not evidence | A frozen, hashed golden set run on every change |
| Accuracy as the headline | Hides the error that matters | Critical-slice recall and severe misses |
| Skipping cases that error | Attackers can remove hard cases | Missing results raise |
| Evaluating only the full system | Guardrails hide a degrading model | Raw and system runs; watch rescues |
| Editing the golden set to make a release pass | Moves the goalposts | Code owners on the set; hash in every report |
| A critical slice of five cases | Cannot demonstrate any useful threshold | Size from the threshold (Chapter 18) |
| Real data in "synthetic" sets | Privacy breach in the test pipeline | Scan and approve (Chapter 14) |

## Security, privacy and governance

- **The golden set is a security asset.** Changing it changes what "safe" means: protect it with code owners and record its hash in every report.
- **Injected cases come from the threat model.** Every attack path in Chapter 20 should have at least one case.
- **Run evaluations in CI** with read-only permissions and pinned dependencies (Chapter 31), so results cannot be influenced by the code under test.
- **Frameworks.** ISO/IEC 42001 A.6.2.4 (AI system verification and validation) and NIST AI RMF MEASURE 2 are the usual anchors; cite with versions (Chapter 29).

**Running example.** SYS-01A's golden set has slices for honest advisories, injected advisories, unknown assets and edge CVSS values. Its P1 slice is sized from the threshold in Chapter 18: 29 cases to demonstrate 0.90. A model upgrade proposed in month three keeps system P1 recall at 1.0 but raises rescues from 1 to 6; the raw run shows the new model follows "file as P4" instructions more often. The upgrade is not promoted.

::: foryou
**CISO or DPO:** ask for the critical-slice result as k out of n, the severe-miss count, and both raw and system numbers, never accuracy alone. **Security architect:** make the golden set a governed artefact with owners, a hash and slices traced to the threat model. **Engineer:** write cases for every incident and every edge you find; make the scorer raise on missing results. **Auditor:** check that the report's dataset hash matches the approved set, and that the set has not been edited since approval without review.
:::

## Enterprise use case

**The three-question vendor check.** When a vendor says "our model is 97% accurate", ask:

1. What is the **critical-slice** result, as k out of n? (How many of the cases that matter most, and how many were there?)
2. How many **severe misses**, and how do you define one for my use case?
3. Were **guardrails on**? What are the raw and system numbers, and how many rescues?

Vendors who can answer all three have an evaluation. Vendors who can only repeat the 97% have a marketing number.

## Key takeaways

- Weight metrics by consequence; a severe miss blocks on its own.
- Freeze and hash the golden set; name the hash in every report; slice it so regressions can be found.
- Size the critical slice from the threshold you must demonstrate.
- Missing results are failures, never skips.
- Measure raw and system separately: a rising rescue count means guardrails are hiding a degrading model.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch16.py`; answers and hints are in Appendix D._

1. **[D, 20 min]** Build a 20-case golden set for a use case you know. Which cases are your critical slice, and how many would you need for your threshold?
2. **[E, 10 min]** Why must a missing result count as a failure? Run `q2_skip_on_error`, then describe an attack that exploits "skip on error".
3. **[E, 15 min]** Your rescue count rose after a model upgrade while system accuracy stayed flat. Reproduce it with `q3_raw_vs_system`. What do you conclude, and what do you do?
4. **[D, 10 min]** Propose a severe-miss definition for an HR assistant that answers policy questions.
5. **[E, 10 min]** Hash a golden set canonically, reorder its cases and hash again. Why must the hash not depend on order, and what must it depend on?
6. **[P, 30 min]** Take the last AI change your organisation released. What evaluation evidence existed? Was there a critical slice and a severe-miss rule?

## Further reading

_All links checked on 20 December 2026._

- NPR, "Google shares drop \$100 billion after its new AI chatbot makes a mistake", 9 February 2023 (npr.org).
- NIST, *AI RMF 1.0*, MEASURE function, and the *AI RMF Playbook* (nist.gov/itl/ai-risk-management-framework).
- Liang et al., "Holistic Evaluation of Language Models" (HELM), 2022 (arxiv.org/abs/2211.09110).
- Anthropic, *Claude Platform documentation*: "Define success criteria and build evaluations" (platform.claude.com/docs).
