# The AIDLC and the Lifecycle Spine

**Learning objective.** Understand the ten-phase AI development lifecycle (AIDLC) as a chain of records that code can check, and the "spine" that says which record each phase must produce at each risk tier. By the end of the chapter you should be able to look at any AI system and say which records it needs, which exist, whether they describe the version that actually ships, and whether release is a GO.

**Before you start.** Read Chapters 1 and 2. You need to be comfortable reading a short YAML file and a Python function. Everything runs offline.

**What you will build.** A release-readiness check over a dossier of phase records. You will break the dossier on purpose (a missing threat model, a risk-accepted record that may never be accepted, a record bound to the wrong commit, a team that declared a lower tier than the system really has) and watch the gate say NO-GO with a precise reason each time.

::: roadmap
**Level:** beginner · **Time:** about 40 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapters 1–2.

1. Why AI governance fails without checkable records
2. Two axes: AI-assisted delivery and the AI system lifecycle
3. The ten phases and what each produces
4. Risk tiers T1–T3 and why tiers set floors
5. The spine: artefacts, tiers, binding and risk acceptance
6. Separation of duties
7. The three running examples
8. Hands-on: composing a release decision from records
:::

::: keyterms
- **AIDLC**: the AI development lifecycle used in this book: ten phases from intake to retirement.
- **Artefact (record)**: a file a phase produces, such as an intake record or threat model, that code can check.
- **Risk tier**: T1 advisory, T2 acts with human approval, T3 autonomous or decides an outcome for a person.
- **Spine**: a data file listing every artefact, the minimum tier that needs it, and its rules.
- **Binding**: proof that a record describes this system, this version and this commit.
- **Risk acceptance**: a named, time-boxed decision to release without a satisfied record.
- **Release gate**: code that composes the records into GO, CONDITIONAL GO or NO-GO.
- **Dossier**: the set of record hashes submitted to the gate for one release.
:::

::: realworld
**A pilot that told businesses to break the law.** In October 2023, New York City announced the MyCity chatbot, built on Microsoft's Azure AI services, to give business owners answers about city rules. In March 2024, about five months after launch, The Markup tested it. The bot told users that landlords did not have to accept tenants with housing vouchers (New York bans discrimination by source of income), that bosses could take a cut of workers' tips, that restaurants could go cash-free (a 2020 city law requires accepting cash) and that there were no rules on informing staff about schedule changes. Its answers were also inconsistent: it told one reporter that landlords *did* have to accept vouchers, and ten other staff members that they did not. The city called it a pilot that would improve, and kept it running.

Consider what records would have changed this. An intake that classed "answers questions about legal obligations, relied on by the public" as high impact; an evaluation set built from the city's own rules, with a pass bar for wrong legal answers; and a release gate that would not go live without those results. None of that needs a better model. It needs a lifecycle in which each phase leaves evidence and release depends on it.

*Source: The Markup, "NYC's AI Chatbot Tells Businesses to Break the Law", 29 March 2024. Checked 20 December 2026.*
:::

## Why this matters

Most organisations now have an AI policy. Very few can answer a simple question about any one AI system: *did it follow the policy?* The policy says "assess risks", "test appropriately", "ensure human oversight". Each team interprets those words differently, records the result in a different place (or nowhere), and release happens when a meeting agrees it should.

This fails in predictable ways:

- **Nobody can tell what was approved.** The risk assessment describes a design from six months ago; the system that shipped has two more tools.
- **Controls drift.** A guardrail was tested before launch and switched off in a configuration change afterwards.
- **Approval is self-approval.** The team that built the system signs its own risk acceptance.
- **Audits become archaeology.** Evidence is assembled after the fact from emails and slides.

The answer this book uses is simple to state: **every phase produces a record that code can check, and release is a computed decision over those records.** A phase is done when its record exists, is bound to what ships, and was approved by someone independent. Release is a composition of records, not a meeting.

## Core concepts

### Two axes

"AI and the software lifecycle" means two different things, and mixing them causes confusion.

1. **AI-assisted delivery**: using AI to build *any* software: planning, writing code, reviewing, testing, deploying. Coding assistants and review bots live here.
2. **The AI system lifecycle**: building *AI systems* safely: the chatbot, the agent, the RAG assistant. This is where risk tiers, evaluations and red teaming live.

This book is about the second axis. The two meet in one place: the records. When a coding agent writes part of an AI system, the system's records still bind to the commit that ships, and the gate still checks them. Chapter 31 deals with the extra supply-chain risks that AI-assisted delivery introduces.

### The ten phases

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \foreach \i/\t in {1/Intake,2/Feasibility,3/Architecture,4/Data,5/Develop,6/Evaluate,7/Threat model,8/Release,9/Operate,10/Improve}{
    \pgfmathsetmacro{\a}{90-(\i-1)*36}
    \node[circle,draw=okgreen,line width=1.2pt,fill=tealsoft,minimum size=1.05cm,text=navy,font=\sffamily\bfseries\small] (p\i) at (\a:3.1cm) {P\i};
    \node[text=inksoft,align=center] at (\a:4.6cm) {\t};
  }
  \foreach \i in {1,...,10}{\pgfmathtruncatemacro{\j}{mod(\i,10)+1}\draw[-stealth,amber,line width=1pt] (p\i) -- (p\j);}
  \node[draw=navy,fill=navy,text=white,rounded corners=3pt,align=center,font=\sffamily\bfseries\small,inner sep=6pt] {Release gate\\[-1pt]{\normalfont\scriptsize composes the records}};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the ten AIDLC phases arranged in a ring, P1 Intake through P10 Improve, each pointing to the next, with P10 pointing back to P1. In the centre is the release gate, which composes the records the phases produce.
:::

The ring is deliberate: improvement (P10) feeds back into intake (P1) whenever a change is big enough to alter the risk tier. Each phase answers one question and leaves one or more records.

| Phase | The question it answers | Produces (examples) | Chapter |
|---|---|---|---|
| P1 Discovery and intake | What is this, and how risky is it? | Intake record, risk tier, register entry | 11 |
| P2 Requirements and feasibility | Should we build it, and with what data? | Feasibility and privacy/AI-impact screen | 12 |
| P3 Architecture | How is it built, and who may do what? | ADRs, identity grants, MCP admission, tool-list digest | 13 |
| P4 Data | What data does it hold, where, for how long? | Data inventory and governance record | 14 |
| P5 Development and integration | Are prompts, guardrails and tools controlled? | Prompt registry, guardrail register, tool risk checklist | 15 |
| P6 Testing and evaluation | Is it good enough, with evidence? | Test and evaluation plan (TEP) decision | 16–19 |
| P7 Security and red teaming | How can it be attacked, and is that contained? | Threat model, red-team report | 20–21 |
| P8 Deployment | Is this exact build safe to release? | Release profile, rollback plan, readiness dossier | 22–23 |
| P9 Operations | Will we notice when it goes wrong? | Escalation owner, operations plan, traces, runbooks | 24–26 |
| P10 Continuous improvement | When must it be re-reviewed or retired? | Review schedule, change triggers, decommissioning plan | 27 |

Phases do not have to run strictly in order. Developers prototype before the threat model is final, and evaluation runs throughout development. The rule that matters is: **work may run ahead of a gate; release may not.**

### Risk tiers

Not every AI system needs every record. A tool that drafts meeting notes for its author does not need a red-team report; an agent that closes security alerts does. The AIDLC uses three tiers:

| Tier | Meaning | Examples |
|---|---|---|
| **T1** Advisory | Output informs a person who decides; no actions | Summarising a document for its reader; drafting code a developer reviews |
| **T2** Acts with approval | Takes actions or informs significant decisions, with a human approving each action | A triage agent that drafts tickets for analyst approval; an HR assistant answering from personal records |
| **T3** Autonomous or outcome-determining | Acts without per-action approval, or decides an outcome for a person | Auto-closing alerts; screening job applicants; approving refunds |

Three rules make tiers useful rather than political:

1. **The tier is computed, not chosen.** The owner declares a tier, and P1's rules compute one from facts (actions, approvals, people impact, data). The higher of the two wins (Chapter 11).
2. **Unknown counts as worst.** If nobody can show that a human approves each action, the system is treated as acting without approval.
3. **Tiers set floors.** A plan may tighten requirements for a tier but never loosen them. A T2 system's evaluation needs at least the T2 sample size, whatever its owner thinks.

### The spine

The **spine** is a YAML file that turns "each tier needs certain records" into data. An excerpt:

```yaml
artefacts:
  p1.intake:
    min_tier: T1
    accepts: [approved]
    binds_to: [system, version, commit, intake_hash]
    risk_acceptable: false
  p2.screen:
    min_tier: T1
    accepts: [approved, conditional]
    binds_to: [system, version, commit]
    risk_acceptable: true          # up to 90 days, named non-owner
  p7.threat_model:
    min_tier: T2
    accepts: [approved]
    binds_to: [system, version, commit, intake_hash]
    risk_acceptable: false         # never, while a Critical blocker exists
```

Each entry says four things:

- **Minimum tier**: which systems need it at all.
- **Accepted statuses**: approved, or also conditional (risk-accepted).
- **Binding**: what the record must name to prove it describes this release.
- **Risk-acceptable**: whether anyone may ever release without it.

Two rules keep the spine honest:

- **The spine must not outrun the gate.** If the spine lists an artefact the gate's code does not understand, the gate stops. Otherwise a new requirement could be added to policy and silently ignored by the tooling.
- **Work may run ahead of a gate; release may not.**

### Binding: does the record describe what ships?

The most common governance failure is not a missing record. It is a record that describes a *different* system: an earlier version, a different repository, a design that changed. Binding closes that gap. Every record names the system ID, the version, the commit it was produced against and, for records that depend on the intake, the intake's hash. The gate compares these with the release.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx] (r1) at (0,1.6) {p1.intake\\\tiny commit abc123};
  \node[bx] (r2) at (0,0.5) {p6.tep\_decision\\\tiny commit abc123};
  \node[hl] (r3) at (0,-0.6) {p7.threat\_model\\\tiny commit old999};
  \node[hl] (r4) at (0,-1.7) {p8.release\_profile\\\tiny missing};
  \node[dk,text width=2.6cm,minimum height=2.4cm] (g) at (4.2,0) {Release gate\\[3pt]\normalfont\tiny completeness\\binding\\status / acceptance\\evidence type};
  \node[ok,text width=2.4cm] (go) at (8.2,1.0) {GO / CONDITIONAL GO};
  \node[hl,text width=2.4cm] (no) at (8.2,-1.0) {NO-GO + reasons};
  \foreach \r in {r1,r2,r3,r4}{\draw[ar] (\r.east) -- (g.west);}
  \draw[ar] (g) -- (go.west);
  \draw[ar] (g) -- (no.west);
  \node[font=\sffamily\tiny,text=amber!80!black,align=center] at (8.2,-1.95) {L3 old999 $\neq$ abc123\\L2 profile missing};
  \node[font=\sffamily\tiny,text=inksoft] at (4.2,-1.8) {release: SYS-01A @ abc123, tier T2};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the gate composing records. Four records feed the release gate for SYS-01A at commit abc123, tier T2. The intake and the evaluation decision are bound to abc123. The threat model is bound to an older commit, old999, and the release profile is missing; both are highlighted. The gate checks completeness, binding, status and acceptance, and evidence type. It outputs either GO or CONDITIONAL GO, or NO-GO with reasons; here the reasons are "L3 old999 differs from abc123" and "L2 profile missing".
:::

Notice what the gate does *not* do: it does not re-decide anything. It does not read the threat model and judge whether it is good. Quality is judged by the independent approver of each record. The gate checks that the right records exist, describe this build, carry acceptable statuses and are backed by the right kind of evidence (real, not mock). That narrowness is what makes it testable.

### Risk acceptance and separation of duties

Sometimes a team should be allowed to release without a satisfied record: a non-critical evaluation slice is slightly below threshold, and the fix is scheduled. The AIDLC allows that as a **risk acceptance**, with three conditions:

- it is time-boxed (at most 90 days in this book's defaults);
- it is signed by a named person who is **not** the system owner;
- the artefact is marked `risk_acceptable: true` in the spine.

Some artefacts can never be risk-accepted: the intake, identity grants, the guardrail register, the threat model while a Critical blocker exists, the release profile and the operations plan. Releasing without them is not taking a risk; it is not knowing what you have released.

**Separation of duties** applies throughout: the approver of a record is never its owner, and at T3 a third signer from security is required for release.

### Three running examples

The book follows three synthetic systems. Each stresses a different part of the lifecycle.

| System | What it does | Why it is hard | Tier |
|---|---|---|---|
| **SYS-01A** Vulnerability-triage agent | Reads CVE feeds and the asset register; drafts tickets | Untrusted feed text drives a security decision | T2 |
| **SYS-02** HR policy assistant (RAG) | Answers employee questions from policies and their own HR record | Personal data, document permissions, erasure | T2 |
| **SYS-06** SOC copilot | Recommends alert closures and host isolation | Actions with operational impact; human reviewers under load | T2–T3 |

Running-example boxes in each chapter apply that chapter's idea to one of these systems. Chapter 32 takes SYS-01A and SYS-02 through every phase.

::: tryit
For SYS-02, the HR policy assistant, pick three phases from the table and write down the record you would ask for first and the one sentence it must contain. For example, P4: "every store holding personal data, with its retention and erasure method".
:::

## Practical demonstration

### Step 1: A complete T2 dossier

The gate lives in `code/aidlc/release.py`. A dossier lists the system, the commit, the declared and computed tiers, and one entry per record. The helper in `code/solutions/ch03.py` builds a complete T2 dossier for SYS-01A:

```python
from aidlc import release
from solutions.ch03 import _dossier
release.readiness(_dossier())
# {'outcome': 'GO', 'tier': 'T2', 'findings': []}
```

### Step 2: Break it four ways

```python
from solutions import ch03
ch03.q2_missing_threat_model()
# {'outcome': 'NO_GO', ..., 'findings': ['L2 p7.threat_model missing']}
ch03.q4_conditional_threat_model()
# {'outcome': 'NO_GO', ..., 'findings': ['L4 p7.threat_model cannot be risk-accepted']}
ch03.q5_stale_binding()
# {'outcome': 'NO_GO', ..., 'findings': ['L3 p6.tep_decision is bound to another system or commit']}
ch03.q6_declared_lower_than_computed()
# {'outcome': 'NO_GO', 'tier': 'T2', 'findings': ['L2 p3.identity_grants missing',
#   'L2 p3.guardrail_register missing', 'L2 p7.threat_model missing', 'L2 p8.release_profile missing']}
```

The last case is the most common in practice: a team declares T1, supplies T1 records, and P1 computes T2 because the system drafts tickets. The gate uses the stricter tier and lists the four missing records.

Risk acceptance of an *acceptable* record is different:

```python
ch03.q4_conditional_screen()
# {'outcome': 'CONDITIONAL_GO', 'tier': 'T2', 'findings': []}
```

### The gate, annotated

```python
def readiness(dossier: dict) -> dict:
    tier = max(dossier["declared_tier"], dossier["p1_tier"],
               key=["T1", "T2", "T3"].index)                                   # (1)
    findings, practice = [], False
    for art in REQUIRED[tier]:                                                  # (2)
        rec = dossier["records"].get(art)
        if rec is None:
            findings.append(f"L2 {art} missing")
            continue
        if rec["system"] != dossier["system"] or rec["commit"] != dossier["commit"]:
            findings.append(f"L3 {art} is bound to another system or commit")  # (3)
        if rec["status"] == "conditional" and art in NEVER_ACCEPTABLE:
            findings.append(f"L4 {art} cannot be risk-accepted")                # (4)
        elif rec["status"] not in ("approved", "conditional"):
            findings.append(f"L4 {art} is {rec['status']}")
        practice |= rec.get("evidence") == "mock"                               # (5)
    if findings:
        return {"outcome": "NO_GO", "tier": tier, "findings": findings}
    if practice:
        return {"outcome": "PRACTICE_PASS", "tier": tier, "findings": []}
    cond = any(r["status"] == "conditional" for r in dossier["records"].values())
    return {"outcome": "CONDITIONAL_GO" if cond else "GO", "tier": tier, "findings": []}  # (6)
```

1. The stricter of the declared and computed tiers decides. A team cannot lower its obligations by declaring a lower tier.
2. Required records come from the tier (in production, from the spine file).
3. Binding: the record must describe this system at this commit. A threat model for last month's code does not cover this release.
4. Some records can never be risk-accepted, whoever signs.
5. Mock evidence (from labs or scripted models) can never produce a real GO; at best it gives `PRACTICE_PASS`, so a practice run cannot be mistaken for a release.
6. Every finding is listed, not just the first, so a team sees all its gaps at once.

::: troubleshoot
- **`KeyError: 'records'`**: your dossier is missing a key; compare with `_dossier()` in `solutions/ch03.py`.
- **You expected CONDITIONAL GO but got NO-GO**: check whether the conditional record is in `NEVER_ACCEPTABLE`.
- **`PRACTICE_PASS` instead of GO**: at least one record has `"evidence": "mock"`. That is intended for lab runs.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Treating the AI policy as the control | A policy says what should happen, not whether it did | Turn each requirement into a record the gate checks |
| Letting teams choose their own tier | Tiers drift down under delivery pressure | Compute the tier at P1; the stricter tier wins |
| Approving documents, not builds | The approved design is not what ships | Bind every record to system, version and commit |
| Owners signing their own risk acceptances | No independent judgement | A named non-owner, time-boxed, recorded |
| Adding requirements to policy without updating the gate | Requirements are silently ignored | The spine must not outrun the gate |
| Counting lab or mock results as release evidence | Practice is mistaken for assurance | Mock evidence can produce at most `PRACTICE_PASS` |

## Security, privacy and governance

- **Never risk-acceptable**: the intake, identity grants, the guardrail register, the threat model while a Critical blocker exists, the release profile, the operations plan, and at T3 the reviewer-assurance plan and rollback plan.
- **Separation of duties**: the approver is not the owner. At T3 a third signer from security is required.
- **Records are evidence for frameworks.** The same records evidence ISO/IEC 42001 clauses (risk assessment, operational control), the NIST AI RMF functions (GOVERN, MAP, MEASURE, MANAGE) and EU AI Act obligations where they apply. Chapter 29 maps them; Chapter 28 covers the regulations.
- **Records hold sensitive information.** Threat models and red-team reports describe how to attack your systems; store them with access control.

**Running example.** SYS-01A's owner declares T1: "it only drafts tickets". P1 computes T2, because drafting tickets is a write action with human approval, and the agent reads untrusted feed text and sensitive asset data. The release gate therefore requires identity grants, a guardrail register, a threat model and a release profile. The first readiness run returns NO-GO with four L2 findings, and the team now has a precise list instead of a debate.

::: foryou
**CISO or DPO:** ask for the readiness output of each AI system, not a slide; the findings list is your risk register for AI. **Security architect:** design records so that they bind to commits; that one property removes most governance drift. **Engineer:** treat the gate like a test suite: run it in CI, and fix findings before review. **Auditor:** sample a release, recompute the readiness decision from the record hashes, and check that each approver was independent of the owner.
:::

## Enterprise use case

**A maturity measure that cannot be gamed.** Pick one live AI system and map it to the spine. For each required artefact, count:

| Count | Meaning |
|---|---|
| **Exists and bound** to the deployed commit | Real control evidence |
| **Exists but unbound** (older design, no commit, wrong version) | Paper compliance |
| **Missing** | Unknown risk |

That three-number count is a better maturity measure than any questionnaire, because it is evidence about a real system, not self-assessment. Repeat it every quarter for each tier. Organisations adopting the AIDLC usually find that the middle number, records that exist but do not describe what ships, is the largest at the start.

## Key takeaways

- A phase is done when its record exists, is bound to what ships, and was approved by someone independent.
- Release is a composition of records, not a meeting; the gate checks, it does not re-decide.
- Tiers are computed, unknown counts as worst, and tiers set floors that plans may only tighten.
- Some records can never be risk-accepted; the rest only by a named non-owner, time-boxed.
- The spine must not outrun the gate; work may run ahead of a gate, release may not.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch03.py`; answers and hints are in Appendix D._

1. **[C, 10 min]** List the artefacts a T2 system needs that a T1 system does not, and justify each in one sentence.
2. **[E, 10 min]** Remove the threat model from a complete T2 dossier and run `readiness`. What is the finding code, and what does it mean?
3. **[C, 5 min]** Why should the threat model never be risk-acceptable while a Critical blocker exists?
4. **[E, 15 min]** Mark the threat model `conditional`, then do the same to the P2 screen instead. Why do the two outcomes differ?
5. **[E, 10 min]** Bind the evaluation decision to an older commit. Which finding appears, and what real-world failure does it represent?
6. **[E, 15 min]** A team declares T1 and supplies T1 records, but P1 computes T2. Run it. How many findings, and why is the stricter tier used?
7. **[P, 20 min]** Pick an AI system you know. For each phase, name the record you would ask for first, and count how many exist and are bound to the deployed version.
8. **[C, 5 min]** What failure does the rule "the spine must not outrun the gate" prevent?

## Further reading

_All links checked on 20 December 2026._

- The Markup, "NYC's AI Chatbot Tells Businesses to Break the Law", 29 March 2024 (themarkup.org).
- NIST, *AI Risk Management Framework (AI RMF 1.0)* and its Playbook (nist.gov/itl/ai-risk-management-framework).
- ISO/IEC 42001:2023, *Artificial intelligence: Management system* (iso.org).
- OWASP GenAI Security Project, *LLM AI Cybersecurity and Governance Checklist* (genai.owasp.org).
