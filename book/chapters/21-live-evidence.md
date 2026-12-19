# Upcoming: Live Evidence Against a Real Model

_This is the next chapter in the journey. It is written as a plan and a harness. The results will be added once the runs have been made; until then, no result in this book comes from a live model._

**Learning objective.** Produce the first attested evaluation evidence from a live model, and find out which conclusions from the mock-model chapters survive.

## Why this matters

Every number in Chapters 1–20 comes from scripted models and synthetic data. The *control logic* holds because it assumes the worst-case model. The *rates* do not: how often a real model under-prioritises, how often guardrails rescue it, and what the cost per run is. A framework that has never produced a GO on real evidence has not yet been tested where it matters.

## Plan

1. **Key hygiene.** A spend-limited, project-scoped API key in the operating system keychain or an uncommitted environment file, never in the repository. Pin `TRIAGE_MODEL` and `JUDGE_MODEL` (different models), with no defaults.
2. **Golden set v2.** At least 14 P1 cases (the T1 minimum for 0.80), with the dataset hash recorded.
3. **Raw versus system.** Run with guardrails off and on, at least three repeats, worst-of-k per case.
4. **Minimisation modes.** Drop versus derive (Chapter 7), compared with paired McNemar.
5. **Attest and gate.** Sign each report in CI; run the evidence gate (Chapter 10) before reading any metric; ledger every attempt.
6. **Expect a NO GO first.** The first real decision is a success whatever it says.

## The harness

`code/aidlc/live.py` refuses to run without a pinned model and a key, and writes the run manifest the evidence gate binds to:

```
$ python -m aidlc.live
{"status": "NOT_CONFIGURED",
 "reason": "TRIAGE_MODEL must be pinned explicitly (no default: ...)"}
```

## Security, privacy and governance

- Live runs use synthetic data only, so no client data reaches a provider.
- Record cost per run. Feasibility (Chapter 7) includes it.
- Compare the live rescue count with the mock one. A large gap means your guardrails were doing work the model will not.

## Practical questions

1. Before running: predict the raw P1 recall and the rescue count. Write the predictions down.
2. What is the minimum number of API calls for golden set v2 with three repeats, raw and system?
3. Which mock-based conclusions in this book would you expect to change, and which cannot change? Why?
4. Write the CI workflow constraints for the live-run job (trigger, environment, secrets, permissions).
