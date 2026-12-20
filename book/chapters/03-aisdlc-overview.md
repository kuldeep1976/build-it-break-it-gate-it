# The AIDLC and the Lifecycle Spine

**Learning objective.** Understand the ten-phase AI development lifecycle (AIDLC) as a chain of checkable records, and the spine that says which record each phase must produce at each risk tier.

## Why this matters

Most organisations have AI policies and no way to tell whether a given system followed them. The answer is to make every phase produce a record that code can check, and to make release a computed decision over those records.

## Core concepts

**Two axes.** *AI-assisted delivery* (using AI to build software: plan, design, build, test, deploy, maintain) and the *AI system lifecycle* (building AI systems safely). This book covers the second, and joins the two through committed artefacts.

**Ten phases.** Each phase produces a record; the release gate composes them.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \foreach \i/\t in {1/Intake,2/Feasibility,3/Architecture,4/Data,5/Develop,6/Evaluate,7/Threat model,8/Release,9/Operate,10/Improve}{
    \pgfmathsetmacro{\a}{90-(\i-1)*36}
    \node[circle,draw=teal,line width=1.2pt,fill=tealsoft,minimum size=1.05cm,text=navy,font=\sffamily\bfseries\small] (p\i) at (\a:3.1cm) {P\i};
    \node[text=inksoft,align=center] at (\a:4.6cm) {\t};
  }
  \foreach \i in {1,...,10}{\pgfmathtruncatemacro{\j}{mod(\i,10)+1}\draw[-stealth,amber,line width=1pt] (p\i) -- (p\j);}
  \node[draw=navy,fill=navy,text=white,rounded corners=3pt,align=center,font=\sffamily\bfseries\small,inner sep=6pt] {Release gate\\[-1pt]{\normalfont\scriptsize composes the records}};
\end{tikzpicture}
\end{center}
```

| Phase | Produces (examples) | Chapter |
|---|---|---|
| P1 Discovery and intake | Intake record, risk tier, register entry | 11 |
| P2 Requirements and feasibility | Feasibility and privacy/AI-impact screen | 12 |
| P3 Architecture | ADRs, identity grants, MCP admission, tool-list digest | 13 |
| P4 Data | Data inventory and governance record | 14 |
| P5 Development and integration | Prompt registry, guardrail register, tool risk checklist | 15 |
| P6 Testing and evaluation | Test and evaluation plan decision | 16–19 |
| P7 Security and red teaming | Threat model, red-team report | 20–21 |
| P8 Deployment | Release profile, rollback plan, readiness dossier, deployment configuration | 22–23 |
| P9 Operations | Escalation owner, operations plan, traces, incident runbooks | 24–26 |
| P10 Continuous improvement | Review schedule, change triggers, decommissioning plan | 27 |

**Risk tiers.** T1 advisory, T2 acts with human approval, T3 autonomous or determines an outcome for a person. Tiers set floors that plans may tighten but never loosen.

**The spine.** A YAML file listing every artefact with its minimum tier, the statuses it accepts, what it must bind to (system, version, commit, intake hash), and whether it may ever be risk-accepted. Two rules keep it honest:

- *The spine must not outrun the gate.* An artefact key the gate does not understand stops the gate.
- *Work may run ahead of a gate; release may not.*

## Three running examples

The book follows three synthetic systems. Each one stresses a different part of the lifecycle.

| System | What it does | Why it is hard | Tier |
|---|---|---|---|
| **SYS-01A** Vulnerability-triage agent | Reads CVE feeds and the asset register; drafts tickets | Untrusted feed text drives a security decision | T2 |
| **SYS-02** HR policy assistant (RAG) | Answers employee questions from policies and their own HR record | Personal data, document permissions, erasure | T2 |
| **SYS-06** SOC copilot | Recommends alert closures and host isolation | Actions with operational impact; human reviewers under load | T2–T3 |

Running-example boxes in each chapter apply that chapter's idea to one of these systems. Chapter 32 takes SYS-01A and SYS-02 through every phase.

## Practical demonstration

The spine is data; the gate is code (Chapter 22, `release.readiness`). A dossier lists each required record by hash, and the gate checks completeness, binding, freshness, authority and evidence type. It re-decides nothing.

## Security, privacy and governance

- Some artefacts can never be risk-accepted: the intake, the threat model while Critical blockers exist, the release profile, identity grants, the operations plan. Others can be accepted for up to 90 days by a named person who is not the owner.
- Separation of duties: the approver is not the owner. At T3 a third signer from security is required.

## Enterprise use case

Map one live AI system to the spine. Count which artefacts exist, which exist but are unbound to the deployed commit, and which are missing. That count is a better maturity measure than any questionnaire.

## Key takeaways

- A phase is done when its record exists, is bound to what ships, and was approved by someone independent.
- Release is a composition of records, not a meeting.

## Practical questions

1. List the artefacts a T2 system needs that a T1 system does not, and justify each.
2. Why should the threat model never be risk-acceptable while a Critical blocker exists?
3. Pick an AI system you know. For each phase, name the record you would ask for first.
4. What failure does the rule "the spine must not outrun the gate" prevent?
