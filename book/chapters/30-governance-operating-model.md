# The AI Governance Operating Model

**Learning objective.** Set up the organisation around the lifecycle: who decides, who builds, who checks, how the inventory is kept, how risk appetite is set, and what the board sees.

## Why this matters

Templates and gates fail when nobody owns them. The most common governance failure is not a missing policy but a missing owner: a threat model nobody reviews, a risk acceptance signed by the system's own builder, an AI system nobody registered.

## Core concepts

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,
  lay/.style={draw=navy,fill=navysoft,rounded corners=3pt,minimum width=12.5cm,minimum height=1.05cm,align=center}]
  \node[lay,fill=navy,text=white] (b) {\textbf{Board and executive}: risk appetite, investment, quarterly AI risk report};
  \node[lay,below=0.25cm of b] (c) {\textbf{AI governance council} (CISO, DPO, legal, risk, business, engineering): policy, tiers, exceptions};
  \node[lay,below=0.25cm of c,fill=tealsoft,draw=teal] (s) {\textbf{Second line}: security architecture, privacy, model risk -- independent review, red team, approvals};
  \node[lay,below=0.25cm of s,fill=ambersoft,draw=amber] (f) {\textbf{First line}: system owners and engineering -- build, operate, produce lifecycle records};
  \node[lay,below=0.25cm of f,fill=white] (a) {\textbf{Third line}: internal audit -- tests that the gates work, samples evidence};
\end{tikzpicture}
\end{center}
```

**Roles and RACI.** For each lifecycle activity: exactly one Accountable role, at least one Responsible role, and separation of duties. The builder does not approve the release, the owner does not accept their own risk, and the author does not review their own threat model.

**The AI inventory.** Every deployed AI system, including vendor features switched on inside existing products, with an owner, a tier, the next review date and the status of its lifecycle records. The intake (Chapter 11) creates the entry; P10 (Chapter 27) keeps it current. Discovery is the hard part: look at expense reports, API gateway logs, SaaS admin consoles and browser extensions.

**Risk appetite in operational terms.** Translate "low appetite for AI risk" into rules the gates enforce:

- which tiers each business unit may deploy;
- the evaluation thresholds per tier;
- which harms may never be risk-accepted;
- the maximum duration of an acceptance (90 days in this book).

**Policy set.** An AI acceptable-use policy (for staff using AI tools), an AI development policy (this lifecycle), a third-party AI policy (vendor questions, MCP admission) and the incident annex (Chapter 26).

**Board reporting.** One page per quarter:

- the inventory count by tier, and the systems not yet registered;
- release decisions (GO, CONDITIONAL GO, NO GO), open Critical blockers and expiring acceptances;
- incidents, overdue reviews and drift alerts;
- regulatory milestones.

**Investment decisions.** Fund the gates before the use cases. The evaluation harness, the identity broker and the evidence pipeline are shared platform costs that make every later AI project cheaper to approve.

## Practical demonstration

```python
governance.check_raci(raci)
# G1 write_threat_model: needs exactly one Accountable role, has 0
# G3 approve_release and build_system share ['eng']: separation of duties
governance.check_inventory({"SYS-01A", "SYS-06"}, inventory, today)
# G4 SYS-06: deployed but not in the AI inventory; G6 SYS-01A: review overdue
```

## Security, privacy and governance

- The independent reviewer (R7 in Chapter 20) is an operating-model role. Name it, or every "mitigated" stays author-assessed.
- ISO/IEC 42001 clauses on leadership, roles and management review are met by this structure. Cite the clause numbers from the standard you hold.

**Running example.** Across SYS-01A, SYS-02 and SYS-06, the council sets T2 as the highest tier allowed without a third signer, assigns the security architecture team as second-line reviewer, and reports quarterly. SYS-06 was found deployed but unregistered: G4 becomes the first item on the board page.

## Enterprise use case

**Operating-model diagnostic (two hours).** Fill the RACI for the ten phases with the client, run the separation-of-duties check, count inventory gaps, and draft the first board page.

## Key takeaways

- One Accountable role per activity, and separation of duties is enforced.
- The inventory includes vendor-embedded AI; discovery is continuous.
- Risk appetite becomes gate thresholds; the board gets one honest page.

## Practical questions

1. Fill the RACI for P7 and P8 in your organisation. Where does separation of duties fail?
2. Name three places to discover unregistered AI in an enterprise.
3. Translate "moderate risk appetite" into three gate thresholds.
4. Draft the first board page for the three running examples.
