# Phase 10: Continuous Improvement and Lifecycle Governance

**Learning objective.** Keep a deployed AI system safe as it changes: change triggers that force exactly the right re-testing, drift detection that prompts re-evaluation, review schedules by tier, feedback loops that grow the evaluation sets, and a decommissioning path that revokes, purges and records. By the end of the chapter you should be able to classify any proposed change to an AI system and say, in one minute, which records it invalidates.

**Before you start.** Read Chapters 3 (the spine), 16 (golden sets) and 22 (release). Everything runs offline.

**What you will build.** A change-trigger table that maps change types to the records they invalidate (with an unclassified change re-running everything), a population stability index (PSI) for drift in decision mixes, an overdue-review check, and a decommissioning checklist for SYS-02.

::: roadmap
**Level:** intermediate · **Time:** about 35 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 3, 16 and 22.

1. Why AI systems change when nobody edits them
2. Change triggers: which records each change invalidates
3. Drift: PSI and what to do about it
4. Review schedules by tier
5. Feedback loops into evaluation and red teaming
6. Decommissioning as a phase
7. The quarterly lifecycle review
8. Hands-on: triggers, drift, overdue reviews, decommissioning
:::

::: keyterms
- **Change trigger**: a rule mapping a change type to the records that must be re-done.
- **Unclassified change**: a change nobody mapped; it re-runs everything.
- **Drift**: a shift in the distribution of inputs or decisions over time.
- **PSI**: population stability index, a simple measure of distribution shift.
- **Review interval**: how often a system's records are reviewed, by tier.
- **Feedback loop**: overrides, reports and incidents becoming new evaluation and red-team cases.
- **Decommissioning**: the recorded retirement of a system: entry point, credentials, stores, evidence, register.
- **Model deprecation**: a provider retiring a model version on a published date.
:::

::: realworld
**When the market moved and the model did not.** Zillow Offers bought homes directly from sellers, at prices informed by Zillow's valuation algorithms, then renovated and resold them. In the third quarter of 2021 it bought 9,680 homes and sold 3,032. On 2 November 2021 Zillow announced it would wind the business down over several quarters and cut about 25% of its workforce of more than 6,400 employees, after losing about \$304 million on the business in the quarter. Chief executive Rich Barton said, "We've determined the unpredictability in forecasting home prices far exceeds what we anticipated."

The forecasts had been built on a market that then changed faster than the model and the business around it could adjust. Drift is not an exotic failure; it is what happens to every model whose world keeps moving. The question is whether you detect it and act before the losses do it for you.

*Sources: NPR, "Zillow will stop buying and renovating homes and cut 25% of its workforce", 3 November 2021; Zillow Group Form 10-Q for Q3 2021 (sec.gov). Checked 20 December 2026.*
:::

## Why this matters

Release is not the end of the lifecycle; it is the start of the longest phase. AI systems change **even when nobody edits them**:

- **Providers ship new model versions** and retire old ones on published dates; aliases such as "latest" move.
- **Input mixes shift**: new vendors in the CVE feed, a reorganisation that changes who asks the HR assistant what.
- **Documents change**: policies are updated, wiki pages are added (and planted).
- **Tools get connected**: a team adds an MCP server "just for one feature".
- **The world changes**: as in the Zillow case, the thing being predicted moves.

Each of these can invalidate a record that the release depended on: an evaluation, a threat model, a P2 screen. Phase 10 turns "keep an eye on it" into rules that say exactly what must be re-done when.

## Core concepts

### Change triggers

Every change type maps to the records it invalidates:

| Change | Re-run |
|---|---|
| Model version | Evaluation (P6), red team (P7), release profile (P8) |
| Prompt version | Evaluation, release profile |
| New tool | Intake (P1), identity grants (P3), threat model (P7), release profile |
| New MCP server | Intake, MCP admission, identity grants, threat model, release profile |
| New data store | P2 screen, P4 inventory |
| Guardrail change | Guardrail register, evaluation |

**An unclassified change re-runs everything.** That rule is deliberately expensive: it makes classifying changes worth the effort, and it means an unforeseen kind of change cannot slip through with no re-testing at all.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[hl] (ch) at (0,0) {Change request\\\tiny type?};
  \node[bx] (tt) at (3.2,0) {Trigger table};
  \node[ok,text width=2.6cm] (sub) at (6.8,0.9) {Classified: re-run the mapped records};
  \node[hl,text width=2.6cm] (all) at (6.8,-0.9) {Unclassified: re-run everything};
  \node[dk] (gate) at (10.2,0) {Release gate\\\tiny (Chapter 22)};
  \draw[ar] (ch) -- (tt); \draw[ar] (tt) -- (sub); \draw[ar] (tt) -- (all);
  \draw[ar] (sub) -- (gate); \draw[ar] (all) -- (gate);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: change control. A change request is looked up in the trigger table by type. A classified change re-runs only its mapped records; an unclassified change re-runs everything. Either way the result goes back through the release gate.
:::

**Pin versions.** Auto-upgrading model aliases bypass every trigger, because no change request is ever raised. Pin exact versions (Chapter 15) and track the provider's deprecation dates so a forced migration is planned, not discovered.

### Drift

Compare the distribution of inputs and decisions over time. The **population stability index** is a simple, widely used measure:

$$\text{PSI} = \sum_i (a_i - e_i)\,\ln\frac{a_i}{e_i}$$

where $e_i$ and $a_i$ are the expected (baseline) and actual shares of category $i$. Common rules of thumb: below 0.1 is **stable**, 0.1–0.25 is **watch**, above 0.25 is **investigate**.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,x=0.55cm,y=0.035cm]
  \foreach \p/\b/\a/\x in {P1/10/40/0,P2/30/30/4,P4/60/30/8}{
    \fill[navysoft,draw=navy] (\x,0) rectangle (\x+1.4,\b);
    \fill[ambersoft,draw=amber] (\x+1.5,0) rectangle (\x+2.9,\a);
    \node[font=\sffamily\tiny] at (\x+1.45,-6) {\p};
    \node[font=\sffamily\tiny] at (\x+0.7,\b+5) {\b\%};
    \node[font=\sffamily\tiny] at (\x+2.2,\a+5) {\a\%};}
  \draw[inksoft] (-0.5,0) -- (11.5,0);
  \fill[navysoft,draw=navy] (13,50) rectangle (13.8,55); \node[anchor=west,font=\sffamily\tiny] at (14,52.5) {baseline month};
  \fill[ambersoft,draw=amber] (13,38) rectangle (13.8,43); \node[anchor=west,font=\sffamily\tiny] at (14,40.5) {this month};
  \node[anchor=west,font=\sffamily\tiny\bfseries,text=amber!80!black] at (13,22) {PSI = 0.62: investigate};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: drift in SYS-01A's decision mix. In the baseline month, 10% of decisions were P1, 30% P2 and 60% P4. This month, 40% are P1, 30% P2 and 30% P4. The population stability index is 0.62, well above the 0.25 "investigate" threshold.
:::

**Drift is a reason to re-evaluate, not a verdict.** A jump in P1 decisions could be a model problem, an injection campaign, or a genuinely worse month for vulnerabilities. The response is to look: re-run the evaluation on fresh cases, check rescues (Chapter 16), and read a sample of decisions.

### Review schedules

Each system has a **next-review date by tier**, for example:

| Tier | Review interval | Also review when |
|---|---|---|
| T1 | 12 months | Any classified change |
| T2 | 6 months | Drift "investigate"; any incident |
| T3 | 3 months | Drift "watch"; any incident; regulatory change |

Overdue reviews are findings in the governance report (Chapter 30). Systems handling personal data may warrant shorter intervals than their tier suggests.

### Feedback loops

Production teaches you things evaluation did not:

- **Analyst overrides** (the analyst changed the AI's priority) become candidate golden-set cases.
- **User reports** ("the assistant told me the wrong carry-over limit") become cases and, if relevant, red-team cases.
- **Incidents** become tests (Chapter 26).
- **Rescues** (the floor overrode the model) show where the model is weak.

One rule: **never feed production data into evaluation sets without the P4 approval for real data** (Chapter 14). Anonymise, or rewrite as a synthetic case with the same structure.

### Decommissioning is a phase

Retiring a system is not deleting a repository. It is a recorded sequence:

1. **Disable the entry point** (users and other systems can no longer reach it).
2. **Revoke credentials and grants** for every agent identity, and add them to the retirement record (Chapter 7).
3. **Remove the system** from tool manifests and MCP pins elsewhere.
4. **Purge its stores** per the P4 inventory, with an empty residual check (Chapter 14).
5. **Archive the audit trail and evidence** for the retention period.
6. **Update the AI register** (Chapter 30).

Anything left out becomes the next McHire-style forgotten identity (Chapter 13).

::: tryit
Think of an AI feature your organisation stopped using. Which of the six decommissioning steps were done? Is its identity still able to authenticate anywhere?
:::

## Practical demonstration

### Step 1: Classify a change

```python
from aidlc.improvement import rerun_required
rerun_required(["model_version"])
# ['p6.tep_decision', 'p7.red_team_report', 'p8.release_profile']
from solutions import ch27
ch27.q1_new_mcp()
# {'classified': ['p1.intake', 'p3.identity_grants', 'p3.mcp_admission',
#                 'p7.threat_model', 'p8.release_profile'],
#  'unclassified_in_base': 9}
```

In the base table, "new MCP server" is unclassified, so it re-runs all nine mapped records. Adding a row for it narrows that to five.

### Step 2: Measure drift

```python
ch27.q2_psi()
# {'same': (0.0, 'stable'), 'shifted': (0.0246, 'stable'), 'flipped': (0.6238, 'investigate')}
```

### Step 3: Overdue reviews and decommissioning

```python
from aidlc.improvement import overdue_reviews
overdue_reviews({"SYS-01A": 100, "SYS-02": 300}, today=200)   # ['SYS-01A']
ch27.q4_decommission_sys02()
# ['disable entry point', 'revoke credentials and grants', ..., 'update AI register',
#  'revoke hr-reader-01 and hr-case-01',
#  'purge index, answer cache, conversation logs, ratings, evaluation copies',
#  'notify employees the assistant is retired; update the transparency notice']
```

### The trigger logic, annotated

From `code/aidlc/improvement.py`.

```python
TRIGGERS = {
    "model_version": ["p6.tep_decision", "p7.red_team_report", "p8.release_profile"],
    "prompt_version": ["p6.tep_decision", "p8.release_profile"],
    "new_tool": ["p1.intake", "p3.identity_grants", "p7.threat_model", "p8.release_profile"],
    "new_data_store": ["p2.screen", "p4.data_inventory"],
    "guardrail_change": ["p5.guardrail_register", "p6.tep_decision"],
}                                                                              # (1)

def rerun_required(changes: list[str]) -> list[str]:
    unknown = [c for c in changes if c not in TRIGGERS]
    if unknown:                                                                # (2)
        return sorted({a for v in TRIGGERS.values() for a in v})
    return sorted({a for c in changes for a in TRIGGERS[c]})                   # (3)

def psi(expected: dict, actual: dict, eps: float = 1e-4) -> float:
    keys = set(expected) | set(actual)
    te, ta = sum(expected.values()) or 1, sum(actual.values()) or 1
    out = 0.0
    for k in keys:
        e, a = max(expected.get(k, 0) / te, eps), max(actual.get(k, 0) / ta, eps)  # (4)
        out += (a - e) * math.log(a / e)
    return round(out, 4)
```

1. The trigger table is data, reviewed like the spine (Chapter 3).
2. Any unclassified change re-runs every mapped record.
3. A set union: several changes in one request re-run each affected record once.
4. Shares are floored at a tiny epsilon so a category that appears or disappears does not divide by zero, while still counting heavily.

::: troubleshoot
- **Every change re-runs everything**: a change type is misspelled or missing from the table; classify it.
- **PSI is huge for a tiny category**: categories with very few items are noisy; group rare categories or require a minimum count before alarming.
- **A model alias changed and no trigger fired**: you are not pinning versions; fix that first.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Floating model aliases | Changes bypass every trigger | Pin versions; track deprecation dates |
| Ad hoc decisions about what to re-test | Inconsistent and forgettable | A trigger table; unclassified = everything |
| Treating drift as a verdict | Over- or under-reaction | Drift triggers re-evaluation |
| No review dates | Systems age silently | Interval by tier; overdue is a finding |
| Production data straight into evaluation sets | Privacy breach in the test pipeline | P4 approval or synthetic rewrites |
| "Decommissioning" by deleting code | Identities, stores and grants linger | The six-step recorded sequence |
| Feedback that goes nowhere | The same errors recur | Overrides, reports and incidents become cases |

## Security, privacy and governance

- **Auto-upgrading model aliases ("latest") bypass every trigger.** Pin versions.
- **ISO/IEC 42001 expects continual improvement and management review** of the AI management system (clauses 9.3 and 10); this phase produces their inputs.
- **NIST AI RMF MANAGE 2.4** covers mechanisms to supersede, disengage or deactivate AI systems; the decommissioning record is the evidence.
- **Regulatory change is a trigger too**: a new obligation (Chapter 28) can invalidate a record that was compliant when approved.

**Running example.** The provider announces a new model version for SYS-01A and a retirement date for the current one. The trigger table requires a fresh evaluation (with attested evidence), a red-team re-run and a new release profile. The old version remains pinned until the new release passes. In the same quarter, PSI on the decision mix reaches 0.31 after a large batch of new vendor advisories; the re-evaluation on fresh cases shows no model regression, and the team records the drift as a genuine change in the input population.

::: foryou
**CISO or DPO:** ask for the trigger table, the list of overdue reviews and the drift levels for every AI system each quarter. **Security architect:** make the trigger table part of change management, so a change request cannot be approved without a change type. **Engineer:** pin every version, and turn overrides and incidents into golden-set cases (synthetic where needed). **Auditor:** sample changes since the last review and check each re-ran the records its type requires; sample a retired system and check all six decommissioning steps.
:::

## Enterprise use case

**The quarterly AI lifecycle review (60 minutes).** For each system in the register:

1. Changes since the last review, their types, and the records they re-ran.
2. Drift levels for inputs and decisions.
3. Overdue reviews.
4. Incidents and new red-team findings, and the tests they produced.
5. Provider deprecation dates in the next two quarters.
6. Systems to decommission, and progress on those already being retired.

The output feeds the governance report (Chapter 30) and the ISO/IEC 42001 management review.

## Key takeaways

- AI systems change even when nobody edits them; release starts the longest phase.
- Every change type maps to the records it invalidates; unclassified changes re-run everything.
- Pin versions; track provider deprecation dates.
- Drift triggers re-evaluation, not conclusions.
- Reviews have dates by tier; feedback becomes evaluation and red-team cases.
- Decommissioning revokes, purges, archives and records.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch27.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Add "new MCP server" to the trigger table. Which records does it invalidate?
2. **[E, 10 min]** Compute PSI for a decision mix you know at two points in time.
3. **[D, 10 min]** Set review intervals per tier for your organisation and justify them.
4. **[D, 15 min]** Write the decommissioning checklist for SYS-02, including its answer cache.
5. **[C, 5 min]** Why should an unclassified change re-run everything, even though that is expensive?
6. **[P, 30 min]** Run the quarterly lifecycle review for one AI system in your organisation.

## Further reading

_All links checked on 20 December 2026._

- NPR, "Zillow will stop buying and renovating homes and cut 25% of its workforce", 3 November 2021 (npr.org).
- Sculley et al., "Hidden Technical Debt in Machine Learning Systems", NeurIPS 2015 (papers.nips.cc).
- ISO/IEC 42001:2023, clauses 9 and 10 (iso.org).
- Anthropic, *Model deprecations* documentation (platform.claude.com/docs).
