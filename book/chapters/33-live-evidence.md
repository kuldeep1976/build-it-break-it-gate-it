# Upcoming: Live Evidence Against a Real Model

_This is the next chapter in the learning journey. It is written as a plan, a harness and a set of predictions. Results will be added once the runs have been made and validated; until then, **no result in this book comes from a live model**._

**Learning objective.** Plan and run the first attested evaluation against a live model, so that the release gate can return a real decision for the first time, and find out which conclusions from the mock-model chapters survive contact with a real model. By the end of the chapter you should be able to set up a live-evaluation job that is safe (spend-limited, synthetic, isolated), honest (pre-registered predictions, every attempt ledgered) and auditable (attested and bound to the commit).

**Before you start.** Read Chapters 4 (real calls), 16–19 (evaluation, statistics, evidence) and 31 (evidence pipeline). You will need an API key from your model provider, with a spend limit, and its SDK to run the harness; without one, it refuses to run, which is itself tested.

**What you will build.** A live run plan, a pre-registration of predictions, the run manifest the evidence gate binds to, and a CI workflow for the live job that keeps the key away from untrusted code.

::: roadmap
**Level:** advanced · **Time:** about 30 minutes reading; the runs themselves take an afternoon · **Prerequisites:** Chapters 4, 16–19 and 31.

1. What mock evidence can and cannot tell you
2. The plan: keys, golden set v2, raw and system runs, minimisation modes
3. Pre-registration: write the predictions first
4. Cost and call budget
5. The harness and the run manifest
6. The CI workflow for live runs
7. What should change, and what cannot
:::

::: keyterms
- **Live evidence**: evaluation results produced by a real model, attested by CI and bound to a commit.
- **Pre-registration**: writing predictions and the analysis plan before running, so results can surprise you.
- **Run manifest**: the record of what ran: model ID, dataset hash, repeats, prompt version, evidence type.
- **Protected environment**: a CI environment that requires approval and holds secrets unavailable to other jobs.
- **First real decision**: the first gate outcome computed on live evidence, whatever it is.
:::

## Why this matters

Every number in this book comes from scripted models and synthetic data. That was deliberate:

- **The control logic holds**, because it was tested against the worst-case model. If a floor stops an obedient model from filing P4, it stops a real one too.
- **The rates do not transfer.** How often a real model under-prioritises, how often guardrails rescue it, how stable it is across repeats, how much a run costs: none of these can come from a script.

A framework that has never produced a GO on real evidence has not yet been tested where it matters. Chapter 22's readiness gate returned PRACTICE\_PASS for SYS-01A precisely because its evidence is mock. This chapter is the path from PRACTICE\_PASS to a real decision.

## Core concepts

### The plan

1. **Key hygiene.** A spend-limited, project-scoped API key in the operating-system keychain or a protected CI secret, never in the repository. Pin `TRIAGE_MODEL` and `JUDGE_MODEL` (different model families; Chapter 17), with no defaults.
2. **Golden set v2.** At least 29 P1 cases (the T2 minimum for 0.90), honest, injected, ambiguous and edge slices, synthetic only, scanned (Chapter 14), and its hash recorded.
3. **Raw versus system.** Run with guardrails off and on, at least three repeats, worst-of-k per case (Chapters 16 and 18).
4. **Minimisation modes.** Drop versus derive (Chapter 12), compared with paired McNemar.
5. **Attest and gate.** Sign each report in CI; run the evidence gate (Chapter 19) before reading any metric; ledger every attempt.
6. **Expect a NO-GO first.** The first real decision is a success whatever it says.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx] (pre) at (0,0) {Pre-register\\\tiny predictions, plan};
  \node[ok] (gs) at (2.8,0) {Golden set v2\\\tiny hashed, synthetic};
  \node[dk] (run) at (5.6,0) {Live CI job\\\tiny raw + system, $\times$3};
  \node[ok] (att) at (8.4,0) {Attest\\\tiny run manifest};
  \node[dk] (gate) at (11.2,0) {Gate\\\tiny first real decision};
  \foreach \a/\b in {pre/gs,gs/run,run/att,att/gate}{\draw[ar] (\a) -- (\b);}
  \node[bx] (led) at (5.6,-1.4) {Attempt ledger};
  \draw[ar] (run) -- (led);
  \node[hl,text width=3.4cm] (cmp) at (11.2,-1.4) {Compare with predictions and mock results};
  \draw[ar] (gate) -- (cmp);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the live-evidence plan. Predictions and the analysis plan are pre-registered; golden set version 2 is hashed and synthetic; a live CI job runs raw and system evaluations with three repeats each and records every attempt in the ledger; the report is attested with its run manifest; the gate makes the first real decision, which is then compared with the predictions and the mock results.
:::

### Pre-registration

Before the first call, write down:

- predicted raw P1 recall and its range;
- predicted rescue count (how often the floor overrides the real model);
- predicted flaky-case share across repeats;
- predicted cost per 100 findings;
- the analysis plan: thresholds, methods, what counts as a regression.

Pre-registration protects against the most human failure in evaluation: deciding after seeing results what they mean. It also makes the results informative: if they match the predictions, you learn your intuition is calibrated; if they do not, you learn something specific.

### Cost and call budget

Count calls before spending:

| Item | Count |
|---|---|
| Critical slice | 29 cases |
| Repeats | 3 |
| Runs | 2 (raw and system) |
| Triage calls for the critical slice alone | 29 × 3 × 2 = **174** |
| Plus | other slices, judge calls, minimisation modes |

Multiply by the expected tokens per call and today's prices (Chapter 4). Set the key's spend limit just above the estimate, so a bug that loops stops at the cap.

### The harness and the run manifest

`code/aidlc/live.py` refuses to run without a pinned model and a key, and writes the run manifest the evidence gate binds to:

```
$ python -m aidlc.live
{"status": "NOT_CONFIGURED",
 "reason": "TRIAGE_MODEL must be pinned explicitly (no default: model changes go through the gate)"}
```

```python
def adapter_from_env(env=os.environ, factory=None):     # factory: your provider's client
    model, key = env.get("TRIAGE_MODEL"), env.get("VENDOR_API_KEY")
    if not model:                                                              # (1)
        raise NotConfigured("TRIAGE_MODEL must be pinned explicitly (no default: ...)")
    if not key:
        raise NotConfigured("no API key in the environment; live evidence cannot be produced")
    ...

def run_manifest(model_id: str, dataset: bytes, repeats: int, prompt_version: str) -> dict:
    if repeats < 3:                                                            # (2)
        raise ValueError("live runs need >= 3 repeats: n is cases, repeats measure stability")
    return {"model": model_id, "dataset_sha256": hashlib.sha256(dataset).hexdigest(),
            "repeats": repeats, "prompt_version": prompt_version, "evidence": "live"}  # (3)
```

1. No default model and no default key: the harness fails closed, so it cannot accidentally run against an unpinned model.
2. Fewer than three repeats is refused (Chapter 18).
3. The manifest names the exact model, dataset hash, repeats and prompt version, and marks the evidence `live`, which is what lets the readiness gate return GO instead of PRACTICE\_PASS.

### The CI workflow for live runs

The live job is the one place a real key meets the repository, so it is isolated:

```yaml
name: live-evaluation
on:
  workflow_dispatch: {}            # manual trigger only; never on pull requests
permissions:
  contents: read                   # least privilege
jobs:
  live:
    runs-on: ubuntu-latest
    environment: live-eval         # protected: required reviewers hold the secret
    steps:
      - uses: actions/checkout@<full-commit-sha>
        with: { persist-credentials: false }
      - run: pip install --require-hashes -r code/requirements-live.lock
      - run: python -m aidlc.live_run --manifest out/manifest.json
        env:
          VENDOR_API_KEY: ${{ secrets.VENDOR_API_KEY }}
          TRIAGE_MODEL: ${{ vars.TRIAGE_MODEL }}
          JUDGE_MODEL: ${{ vars.JUDGE_MODEL }}
```

Never trigger it from pull requests from forks, never let it share caches with untrusted workflows (Chapter 31), and sign its report in a separate step whose identity is the CI evaluator (Chapter 19). The `live_run` entry point and its lock file are part of the upcoming work.

### What should change, and what cannot

| Conclusion | Can it change with a real model? |
|---|---|
| The floor stops a P4 for a critical finding | **No**: the floor is code; it was tested against the worst case |
| `send_email` is never offered to the triage agent | **No**: the offered set is code |
| Retrieval never returns restricted text to the wrong role | **No**: enforced below the model |
| Raw P1 recall | **Yes**: this is what we are measuring |
| Rescue count | **Yes**: a large live rescue count means guardrails do work the model will not |
| Flaky-case share | **Yes** |
| Cost per run | **Yes** |
| Whether the gate says GO | **Yes**: for the first time, it can |

::: tryit
Before reading on, write your predictions for SYS-01A's live run: raw P1 recall, rescue count out of 29, and the share of flaky cases. Keep them; Question 1 asks for them.
:::

## Security, privacy and governance

- **Live runs use synthetic data only**, so no client data reaches a provider.
- **Record cost per run.** Feasibility (Chapter 12) includes it.
- **Compare the live rescue count with the mock one.** A large gap means your guardrails were doing work the model will not.
- **Treat the first live report like any release evidence**: attested, bound, ledgered, and reviewed by someone other than its author.

::: foryou
**CISO or DPO:** ask when each AI system last produced live, attested evidence; "PRACTICE\_PASS" systems are not released, whatever the slides say. **Security architect:** own the protected environment and the live-run workflow pattern. **Engineer:** pre-register before you run, and never rerun until green. **Auditor:** check the ledger for the number of attempts before the reported one.
:::

## Key takeaways

- Mock evidence proves control logic; only live evidence measures rates.
- Pre-register predictions and the analysis plan.
- Budget calls and set the spend limit before the first run.
- Run live jobs manually, in a protected environment, with least privilege, never on fork pull requests.
- The first real decision is a success whatever it says.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Answers and hints are in Appendix D._

1. **[P, 10 min]** Before running: predict the raw P1 recall and the rescue count. Write the predictions down.
2. **[C, 10 min]** What is the minimum number of API calls for golden set v2 with three repeats, raw and system?
3. **[C, 10 min]** Which mock-based conclusions in this book would you expect to change, and which cannot change? Why?
4. **[D, 15 min]** Write the CI workflow constraints for the live-run job (trigger, environment, secrets, permissions).

## Further reading

_All links checked on 20 December 2026._

- Your model provider's documentation on pricing, rate limits and evaluation.
- GitHub Docs, *Using environments for deployment* and *Security hardening for GitHub Actions* (docs.github.com).
- Nosek et al., "The preregistration revolution", *PNAS*, 2018.
