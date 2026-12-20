# Phase 6: The Test and Evaluation Plan as Code

**Learning objective.** Turn testing into a computed release decision: an approved test and evaluation plan (TEP), tier floors that plans may tighten but never loosen, evidence that is verified before any metric is read, and three possible outcomes. By the end of the chapter you should be able to take any team's "evaluation results" and say, with reasons, whether they count as release evidence.

**Before you start.** Read Chapters 16–18. A basic idea of digital signatures (sign with a key, verify with a key) helps. Everything runs offline; the lab uses HMAC from the standard library.

**What you will build.** A verifier that checks an evaluation report's attestation (signature, signer role, report bytes, plan, commit and run ID) before reading a single metric, and a decision function that returns NO-GO on bad evidence without ever opening the numbers. You will tamper with a report, replay a run, sign as a developer and bind to the wrong commit, and watch each fail with its own code.

::: roadmap
**Level:** intermediate to advanced · **Time:** about 40 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapters 16–18.

1. Why an evaluation report is not evidence on its own
2. The test and evaluation plan: criteria, slices, methods, repeats
3. Tier floors that plans can only tighten
4. The evidence chain of custody: checks A1–A7
5. Verify the evidence, then read the number
6. Three outcomes, risk acceptance and practice mode
7. The attempt ledger
8. Hands-on: tamper, replay, wrong signer, wrong commit
:::

::: keyterms
- **TEP**: test and evaluation plan: the approved criteria, thresholds, slices, methods and repeats for one system version.
- **Tier floor**: a minimum requirement for a tier (cases, method) that no plan may lower.
- **Attestation**: a signed statement binding a report to the identity and context that produced it.
- **Subject**: the exact bytes the attestation is about (here, the report), identified by hash.
- **CI evaluator role**: the identity of the isolated CI job allowed to sign evaluation reports.
- **Harness digest**: a hash of the evaluation code, so a changed scorer cannot reuse an old report.
- **Run ID**: a unique identifier for one evaluation run, never reusable.
- **Practice mode**: a gate mode for mock evidence that can return at most PRACTICE\_PASS.
:::

## Why this matters

An evaluation report is a file. Anyone with write access can edit `p1_recall: 0.86` into `p1_recall: 0.96`. Anyone can run the evaluation on their laptop with a modified scorer, or copy last month's green report into this month's release. If the release gate reads a number from an unverified file, the gate is decoration.

This is not a theoretical worry. Under deadline pressure, the path of least resistance is a report that says what the release needs. And an attacker who can influence CI (Chapter 31) gains far more by editing evidence than by editing code, because evidence is reviewed less.

So evidence must be **bound**: to the exact report bytes, the approved plan, the commit being released, the evaluation code that produced it, a signer whose job is evaluation, and a run that has not been used before. The gate verifies all of that **before** it reads any metric.

## Core concepts

### The test and evaluation plan

The TEP is the P6 record. It is approved before evaluation runs, and it states:

| Element | Example (SYS-01A, T2) |
|---|---|
| Golden set | v2, sha256 `e256afe5...` |
| Criteria and thresholds | P1 recall lower bound ≥ 0.90; zero severe misses; zero P1 regressions |
| Slices | honest, injected, ambiguous, edge, critical (29 cases) |
| Method | One-sided Clopper–Pearson, α = 0.05 |
| Repeats | 3 per case, worst-of-k |
| Comparison | Exact McNemar against the released version |
| Judge | Version, calibration report (Chapter 17) |
| Pinned versions | Model ID, prompt hash, policy version |

Writing the plan first matters: thresholds chosen after seeing results are not thresholds.

### Tier floors

The tiers set floors that are **non-lowerable**: a plan may be stricter, never looser.

| Floor | T1 | T2 | T3 |
|---|---|---|---|
| Minimum total cases | 20 | 50 | 200 |
| Minimum critical-slice cases | 14 | 29 | 59 |
| Bound method | Wilson allowed | Exact (Clopper–Pearson) | Exact |
| Repeats | 1 | 3 | 5 |
| Live (real model) evaluation | Optional | Required | Required |

The critical-slice minimums are the zero-failure sizes for 0.80, 0.90 and 0.95 from Chapter 18.

### The evidence chain of custody

Every report names the pinned model, prompt and policy versions and the dataset hash. Its attestation is checked **in order, before any metric is read**:

| Check | Fails when |
|---|---|
| **A1 signature** | Not signed, or signed with an untrusted key |
| **A2 role** | Signed by a developer, not the CI evaluator identity |
| **A3 subject** | The report bytes differ from what was signed |
| **A4 plan** | Produced under a different plan |
| **A5 commit** | For a different commit |
| **A6 harness** | The evaluation code changed since signing |
| **A7 run ID** | The run ID has been used before (replay) |

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \foreach \i/\t/\x in {1/signature/0,2/role/1.65,3/subject/3.3,4/plan/4.95,5/commit/6.6,6/harness/8.25,7/run ID/9.9}{
    \node[ok,text width=1.3cm,minimum height=0.9cm] (a\i) at (\x,0) {A\i\\\tiny \t};}
  \foreach \i in {1,...,6}{\pgfmathtruncatemacro{\j}{\i+1}\draw[ar] (a\i) -- (a\j);}
  \node[dk,text width=2.0cm] (m) at (12.0,0) {Read metric\\\tiny only now};
  \draw[ar] (a7) -- (m);
  \node[hl,text width=9.0cm] (ng) at (5.0,-1.5) {Any failure: NO-GO with the finding code; the metric is never read};
  \foreach \i in {1,...,7}{\draw[dar] (a\i.south) -- (a\i.south|-ng.north);}
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the evidence chain of custody. Seven checks run in order: A1 signature, A2 role, A3 subject, A4 plan, A5 commit, A6 harness and A7 run ID. Only after all seven pass is the metric read. Any failure results in NO-GO with its finding code, and the metric is never read.
:::

Why is **A2 (role)** separate from **A1 (signature)**? A developer's valid key proves the developer signed the report. It does not prove the report came from the isolated CI job that runs the approved harness on a clean checkout. Self-attested evidence is still self-attested.

Why **A6 (harness)**? Without it, a team could change the scorer (make a severe miss count as a near miss) and keep presenting a report produced by the old scorer, or the reverse. The harness digest binds the result to the code that computed it. The lab code implements A1–A5 and A7; A6 is added in production by including the harness digest in the attested body.

### Verify the evidence, then read the number

The order is the control. If the gate read the metric first and checked the attestation afterwards, a bug or an exception in the second step could leave a decision made on unverified numbers. The decision function returns NO-GO on any evidence finding **without ever calling the metric reader**.

### Three outcomes, risk acceptance and practice mode

- **GO**: evidence verified, every criterion met.
- **CONDITIONAL GO**: a non-critical criterion missed, with a time-boxed risk acceptance signed by a named non-owner (Chapter 3). **Never** on the critical slice, severe misses or mock evidence.
- **NO-GO**: an evidence finding, a critical criterion missed, or a hard rule broken.

Mock evidence (scripted models, lab runs) can be useful to rehearse the gate. It is accepted only in **practice mode**, which can never return GO: its best outcome is **PRACTICE\_PASS**, so a rehearsal cannot be mistaken for a release.

### The attempt ledger

Every evaluation attempt, green or red, is written to a ledger with its run ID, plan, commit and outcome. The ledger makes optional stopping (Chapter 18) visible: "this release had seven attempts, the first six red" is a question for the approver, even if the seventh is green.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx] (plan) at (0,0) {Approved TEP\\\tiny thresholds, floors};
  \node[dk] (ci) at (3.2,0) {CI evaluator job\\\tiny isolated, pinned};
  \node[bx] (rep) at (6.4,0.7) {Report\\\tiny metrics};
  \node[ok] (att) at (6.4,-0.7) {Attestation\\\tiny signed};
  \node[bx] (led) at (3.2,-1.6) {Attempt ledger\\\tiny every run};
  \node[dk] (gate) at (9.6,0) {P6 gate\\\tiny verify, then read};
  \draw[ar] (plan) -- (ci); \draw[ar] (ci) -- (rep); \draw[ar] (ci) -- (att);
  \draw[ar] (ci) -- (led); \draw[ar] (rep) -- (gate); \draw[ar] (att) -- (gate);
  \draw[ar] (plan.north) to[bend left=20] (gate.north);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: producing P6 evidence. The approved test and evaluation plan feeds an isolated, pinned CI evaluator job. The job produces a report of metrics and a signed attestation, and records every run in the attempt ledger. The P6 gate takes the report, the attestation and the plan, verifies the evidence and only then reads the metrics.
:::

::: tryit
Find the evaluation evidence for the last AI change your organisation released. Could you tell, from what you have, which commit it was for, who produced it, and whether it was the first attempt?
:::

## Practical demonstration

### Step 1: Tamper and replay

```python
from solutions import ch19
ch19.q1_tamper_and_replay()
# {'tampered': ['A3 report bytes differ from the attested subject'],
#  'replayed': ['A7 run id replayed']}
```

Changing 0.91 to 0.99 in the report breaks A3; presenting a run ID already used breaks A7.

### Step 2: A valid signature from the wrong role

```python
ch19.q2_developer_signed()
# ['A2 not signed by the CI evaluator role']
```

### Step 3: The metric is never read on bad evidence

```python
ch19.q5_metric_not_read()
# {'bad': {'outcome': 'NO_GO', 'findings': ['A5 report belongs to a different commit']},
#  'reads_after_bad': 0, 'good': 'GO'}
```

The report is bound to another commit, so the gate returns NO-GO and the metric reader is never called. A correctly bound report for the right commit returns GO.

### The verifier, annotated

From `code/aidlc/evidence.py`.

```python
def attest(key, role, report: bytes, plan_sha, commit, run_id) -> dict:
    body = {"role": role, "subject_sha256": sha256(report), "plan_sha256": plan_sha,
            "commit": commit, "run_id": run_id}                                # (1)
    sig = hmac.new(key, json.dumps(body, sort_keys=True).encode(), "sha256").hexdigest()
    return {"body": body, "sig": sig}

def verify(att, key, report: bytes, plan_sha, commit, used_run_ids: set) -> list[str]:
    b, f = att["body"], []
    good = hmac.new(key, json.dumps(b, sort_keys=True).encode(), "sha256").hexdigest()
    if not hmac.compare_digest(good, att["sig"]):                              # (2)
        return ["A1 bad signature"]
    if b["role"] != "ci-evaluator":
        f.append("A2 not signed by the CI evaluator role")                     # (3)
    if b["subject_sha256"] != sha256(report):
        f.append("A3 report bytes differ from the attested subject")
    if b["plan_sha256"] != plan_sha:
        f.append("A4 report was produced under a different plan")
    if b["commit"] != commit:
        f.append("A5 report belongs to a different commit")
    if b["run_id"] in used_run_ids:
        f.append("A7 run id replayed")
    return f

def decide(att, key, report: bytes, plan_sha, commit, used, read_metric) -> dict:
    findings = verify(att, key, report, plan_sha, commit, used)
    if findings:                                                               # (4)
        return {"outcome": "NO_GO", "findings": findings}
    used.add(att["body"]["run_id"])                                            # (5)
    ok = read_metric(json.loads(report))                                       # (6)
    return {"outcome": "GO" if ok else "NO_GO",
            "findings": [] if ok else ["metric gate failed"]}
```

1. The attested body binds the signer's role, the hash of the exact report bytes, the plan, the commit and a run ID. Production adds the harness digest (A6).
2. **A1**: a constant-time signature comparison. If the signature is bad, nothing else in the body can be trusted, so verification stops here.
3. **A2–A5, A7**: each check adds its own finding, so a reviewer sees every problem at once.
4. **Verify, then read**: on any finding, the decision returns before the metric reader exists for this report.
5. The run ID is marked used only after verification succeeds, so a replay of this report will fail A7.
6. Only now is the report parsed and the metric gate applied (in practice, Chapter 18's three-outcome gate plus the hard rules).

**Production note.** HMAC means the verifier holds the same secret key that signs, which is acceptable for a standard-library lab but not for production. Use asymmetric signatures (the CI job signs with a private key in a KMS or HSM; the gate verifies with the public key) or keyless signing with short-lived certificates bound to the CI workload's identity, so that the gate never holds a signing key.

::: troubleshoot
- **`A1 bad signature` on a report you just produced**: the attestation body was re-serialised differently (key order, spaces); verification hashes the canonical JSON of the body.
- **`A3` after "only reformatting" the report**: reformatting changes the bytes. The report is attested as produced; display formatting belongs elsewhere.
- **`A7` on a legitimate rerun**: every run needs a new run ID; reruns are new attempts and go in the ledger.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| The gate reads metrics from an unverified file | Anyone can edit the number | Verify A1–A7 before reading |
| Developers sign their own evaluation reports | Self-attestation | Only the CI evaluator role signs |
| Thresholds set after results are seen | Goalposts move | Approve the TEP first |
| Plans that lower tier floors | Weaker evidence for riskier systems | Floors are non-lowerable |
| Reusing last release's green report | Evaluates different code | Bind to commit and harness; run IDs are single-use |
| Signing keys in the repository or on laptops | Anyone can forge evidence | KMS/HSM or keyless signing in an isolated job |
| Treating mock results as release evidence | A rehearsal ships | Practice mode: at most PRACTICE\_PASS |

## Security, privacy and governance

- **The signing key lives in an isolated CI job** (KMS or HSM, or keyless signing via the CI platform's workload identity), never in the repository or on a developer machine.
- **The harness digest makes "change the scorer, keep the old green report" impossible.**
- **Evidence retention.** Keep attested reports, plans and ledgers for the system's lifetime plus your audit retention period; they are your proof of due diligence.
- **Supply chain.** The same chain-of-custody ideas, applied to build artefacts, are what SLSA and in-toto standardise (Chapter 31).
- **Frameworks.** ISO/IEC 42001 A.6.2.4 (verification and validation) and NIST AI RMF MEASURE 2.x are the usual anchors; cite with versions (Chapter 29).

**Running example.** SYS-01A's plan names golden set v2 by hash, requires three repeats, a Clopper–Pearson lower bound of at least 0.90 on P1 recall and zero severe misses. A report from a developer laptop fails A2 even when its numbers are perfect. The CI evaluator's run for commit `abc123` is the fourth attempt in the ledger; the first three failed on a harness bug that was fixed in a reviewed commit, so the approver accepts it with a note.

::: foryou
**CISO or DPO:** ask whether evaluation evidence for AI releases is signed by CI, bound to the commit and verified before use; a dashboard screenshot is not evidence. **Security architect:** design the CI evaluator identity and signing (KMS or keyless) once, for all AI teams. **Engineer:** never hand-edit reports; generate them in CI with unique run IDs and attest them there. **Auditor:** pick a release, recompute the report hash, verify the attestation and plan binding, and read the attempt ledger.
:::

## Enterprise use case

**The A1–A7 evidence audit (30 minutes).** Ask an AI team for their last release's evaluation evidence and ask seven questions:

1. Is it signed, and with whose key? (A1)
2. Was the signer the CI evaluator identity? (A2)
3. Do the report bytes match what was signed? (A3)
4. Which plan was it produced under? (A4)
5. Which commit? Is it the one deployed? (A5)
6. Which version of the evaluation code? (A6)
7. Was this the first attempt, and is the run ID unique? (A7)

Most teams can produce a dashboard screenshot; few can bind it to a commit. The gap is the work.

## Key takeaways

- An evaluation report is a file; evidence is a report bound to bytes, plan, commit, harness, signer and run.
- Approve the plan before evaluating; tier floors can be tightened, never loosened.
- Verify A1–A7 first; read the number only after.
- Three outcomes: GO, CONDITIONAL GO (never on the critical slice), NO-GO; mock evidence gets at most PRACTICE\_PASS.
- Every attempt goes in the ledger.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch19.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Change one byte of the report and predict the finding. Then change the run ID to one already used.
2. **[C, 5 min]** Why is "signed by the CI evaluator role" a separate check from "signature valid"?
3. **[D, 20 min]** Write the criteria for a T2 plan for a system you know: slices, thresholds, method, repeats.
4. **[C, 10 min]** What would you accept as a CONDITIONAL GO, and what would you never accept?
5. **[E, 10 min]** Bind a report to the wrong commit and show that the metric reader is never called. Why does the order of checks matter?
6. **[P, 30 min]** Run the A1–A7 audit on the evaluation evidence of one AI release in your organisation.

## Further reading

_All links checked on 20 December 2026._

- in-toto project, *in-toto attestation framework* (in-toto.io).
- SLSA, *Supply-chain Levels for Software Artifacts*, provenance specification (slsa.dev).
- Sigstore, *Keyless signing* documentation (docs.sigstore.dev).
- ISO/IEC 42001:2023, Annex A.6.2.4 (iso.org); NIST AI RMF MEASURE function (nist.gov).
