---
name: aidlc-evaluation-gate
description: "Design and gate AI evaluations (Phase 6): hashed golden sets with slices, security-weighted metrics (critical-slice recall, severe misses that hard-block), raw versus guardrailed runs, one-sided Clopper-Pearson lower bounds instead of point estimates, critical-slice sample sizes (14/29/59 cases for 0.80/0.90/0.95), worst-of-k repeats, paired McNemar regression tests, hardened LLM-as-judge design, and evidence chain of custody (signed, commit-bound, non-replayable reports; every attempt ledgered). Use when someone asks how to test or evaluate an LLM app or agent, whether a vendor's accuracy claim means anything, how many test cases they need, whether a model upgrade is a regression, how to use an LLM as a judge safely, or how to make evaluation evidence auditable."
license: Apache-2.0
---

# Evaluation, statistics and the test-and-evaluation plan (Phase 6)

## Workflow

1. **Golden set.** Frozen, canonically hashed, sliced (honest, injected, ambiguous, edge, critical). Cases come from real decisions (approved or synthetic), the threat model, edges and past incidents. Missing results are failures, never skips.
2. **Size the critical slice from the threshold** with `sample-size`: all-pass n for 0.80/0.90/0.95 is 14/29/59. A smaller slice can only return INSUFFICIENT_EVIDENCE.
3. **Score** with `eval-score`: critical-slice recall, under-prioritisation, severe misses (hard block regardless of everything else), rescues by guardrails. Run raw (guardrails off) and system; a flat system score with rising rescues hides a degrading model.
4. **Gate on the bound** with `stats-gate`: PASS only if the one-sided 95% lower bound meets the threshold; INSUFFICIENT_EVIDENCE means add cases, not sign it off. n is cases; repeats measure stability (worst-of-k, report flaky cases).
5. **Compare versions paired** with `mcnemar` (b = passed before, fails now; c = the reverse). Any critical-slice regression blocks, whatever the p-value.
6. **LLM-as-judge.** Code checks first (and can veto without calling the judge); the judge returns evidence per dimension, never a verdict (a `verdict` key is a contract violation); random canary echoed; failures go to `needs_human`; the judge may only tighten; different, pinned model from the generator; calibrate (kappa, false-pass rate, verbosity and position tests, ≥50 human-labelled cases at T2).
7. **Plan and evidence.** Approve the plan before running (`assets/templates/p6-test-evaluation-plan.md`); tier floors can be tightened, never lowered. Verify evidence before reading any metric: signature, CI-evaluator role, report bytes, plan, commit, harness digest, unused run ID. Mock evidence can reach PRACTICE_PASS at most. Ledger every attempt (rerun-until-green is optional stopping).

## Deliverable

The TEP, slice sizes, gate outcomes with bounds, regression verdicts, and evidence findings. For vendor claims, convert to k of n with a bound and say what it does and does not support.

## Running the checks

The checks are bundled in `scripts/` (Python 3.11+, standard library only; PyYAML only if you feed YAML).

```bash
python3 scripts/aidlc_check.py list                      # all commands and their input keys
python3 scripts/aidlc_check.py <command> input.json      # prints JSON; '-' reads stdin
```

Worked inputs for this skill's commands are in `assets/examples/`; copy one and edit it rather than writing input from scratch. The checks are deterministic: they decide *whether a record is complete, bound and consistent*. Judgement about whether a design is *right* stays with the people named in the record, so always present the findings with your own explanation, not as a verdict on their own.

Commands used by this skill:
- `eval-score`: see `assets/examples/eval-score.json`
- `stats-gate`: see `assets/examples/stats-gate.json`
- `sample-size`: see `assets/examples/sample-size.json`
- `mcnemar`: see `assets/examples/mcnemar.json`

## Principles behind every check

- **Unknown means worst.** A missing tier, label, approval or answer is scored as the riskiest value, because that is what an attacker or a data error will exploit. Say this when a result surprises the user.
- **The model proposes, code disposes.** No control may depend on the model behaving well; ask "what happens if the model obeys the attacker?"
- **A claim is not evidence.** A control counts when a test shows what it catches, bound to the version that ships.
- **Synthetic data in examples.** Use the user's real data only if they have said it may be used; never paste client data into examples you keep.

## Source

Based on *Build It, Break It, Gate It: A Practical Guide to Secure AI Development* (Kuldeep Tomar, Apache 2.0), github.com/kuldeep1976/build-it-break-it-gate-it. Framework and regulatory references must be verified against current primary sources before client use; nothing here is legal advice.
