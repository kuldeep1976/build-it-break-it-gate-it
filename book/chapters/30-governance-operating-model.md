# The AI Governance Operating Model

**Learning objective.** Set up the organisation around the lifecycle: who decides, who builds, who checks, how the AI inventory is kept complete, how risk appetite becomes gate thresholds, and what the board sees each quarter. By the end of the chapter you should be able to run a two-hour operating-model diagnostic with a client and leave with a RACI that passes separation-of-duties checks, a list of unregistered AI, and a draft board page.

**Before you start.** Read Chapters 3 (spine and gates), 11 (intake) and 28 (regulations). Everything runs offline.

**What you will build.** RACI and inventory checks (one Accountable per activity, someone Responsible, separation of duties, every deployed system registered with an owner, tier and review date), risk appetite expressed as gate thresholds, and a one-page board summary generated from the records for the three running examples.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 3, 11 and 28.

1. Why governance fails: missing owners, not missing policies
2. Three lines and the AI governance council
3. RACI with separation of duties
4. The AI inventory and how to find unregistered AI
5. Risk appetite in operational terms
6. The policy set
7. Board reporting and investment decisions
8. Hands-on: RACI, inventory, appetite, board page
:::

::: keyterms
- **Operating model**: who does what, who decides and who checks, around the AI lifecycle.
- **Three lines**: first line builds and operates; second line reviews independently; third line (audit) tests that the system works.
- **AI governance council**: the cross-functional body that sets AI policy, tiers and exceptions.
- **RACI**: Responsible, Accountable, Consulted, Informed, per activity.
- **Separation of duties**: the same person or team may not both do and approve.
- **AI inventory**: the register of every AI system in use, including vendor-embedded features.
- **Risk appetite**: how much risk the organisation will accept, expressed as enforceable thresholds.
- **Shadow AI**: AI in use without registration or review.
:::

::: realworld
**A ban, and a list of what was missing.** On 19 December 2023, the US Federal Trade Commission announced a proposed order banning Rite Aid from using facial-recognition technology for surveillance for five years. From 2012 to 2020, according to the FTC, Rite Aid had used AI-based facial recognition in hundreds of stores to identify customers it suspected of shoplifting. The system produced false matches against its "persons of interest" database, leading employees to follow, search and publicly accuse customers, sometimes calling the police, and false positives were more likely in stores in plurality-Black and Asian communities. The FTC's list of failures reads like a governance checklist: Rite Aid did not assess the risk of misidentifying customers, did not test accuracy before deployment or ask its vendors about testing, did not prevent low-quality images being used, did not monitor accuracy afterwards, and did not adequately train staff or enforce a policy for reporting bad matches. The order requires a comprehensive programme of safeguards, deletion of the images and of any algorithms built from them, notice to affected consumers, independent assessments and annual certification by the chief executive.

Every missing item has an owner in a working operating model: risk assessment (P1 and P2), testing (P6), vendor questions (the third-party AI policy), monitoring (P9), training and escalation (the RACI). The technology failed; the governance around it was absent.

*Source: US Federal Trade Commission, press release, 19 December 2023 (ftc.gov). Checked 20 December 2026.*
:::

## Why this matters

Templates and gates fail when nobody owns them. The most common governance failure is not a missing policy but a **missing owner**:

- a threat model nobody reviews, so every "mitigated" is author-assessed;
- a risk acceptance signed by the system's own builder;
- an AI system nobody registered, so none of the lifecycle applied;
- a vendor feature switched on in a SaaS console, outside every review.

The operating model is what makes the lifecycle in this book run: it puts names against activities, separates doing from approving, keeps the inventory complete and turns the board's risk appetite into numbers the gates enforce.

## Core concepts

### Three lines and the council

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,
  lay/.style={draw=navy,fill=navysoft,rounded corners=3pt,minimum width=12.5cm,minimum height=1.05cm,align=center}]
  \node[lay,fill=navy,text=white] (b) {\textbf{Board and executive}: risk appetite, investment, quarterly AI risk report};
  \node[lay,below=0.25cm of b] (c) {\textbf{AI governance council} (CISO, DPO, legal, risk, business, engineering): policy, tiers, exceptions};
  \node[lay,below=0.25cm of c,fill=tealsoft,draw=okgreen] (s) {\textbf{Second line}: security architecture, privacy, model risk -- independent review, red team, approvals};
  \node[lay,below=0.25cm of s,fill=ambersoft,draw=amber] (f) {\textbf{First line}: system owners and engineering -- build, operate, produce lifecycle records};
  \node[lay,below=0.25cm of f,fill=white] (a) {\textbf{Third line}: internal audit -- tests that the gates work, samples evidence};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the AI governance operating model in five layers. At the top, the board and executive set risk appetite and investment and receive a quarterly AI risk report. Below, the AI governance council (CISO, DPO, legal, risk, business and engineering) sets policy, tiers and exceptions. The second line (security architecture, privacy, model risk) reviews independently, red-teams and approves. The first line (system owners and engineering) builds, operates and produces lifecycle records. Internal audit, the third line, tests that the gates work and samples evidence.
:::

- The **first line** produces the records: intake, screens, ADRs, evaluations, operations plans.
- The **second line** reviews and approves them independently: threat-model reviewer (Chapter 20's R7), red team, privacy, model risk.
- The **third line** tests that the gates themselves work: does the release gate really refuse an unbound record? Is the inventory complete?
- The **council** sets policy, tier thresholds and exceptions, and escalates to the executive what it cannot decide.

### RACI with separation of duties

For each lifecycle activity: **exactly one Accountable** role, **at least one Responsible** role, and **separation of duties** where it matters:

| Pair that must be separated | Why |
|---|---|
| Build the system / approve the release | Builders under deadline pressure approve their own work |
| Own the system / approve a risk acceptance | Owners accept their own risks |
| Write the threat model / review it | Authors cannot see their own blind spots |

These checks are mechanical, so they are code (`check_raci`): a RACI that fails them is a finding before anyone debates it.

### The AI inventory

Every AI system in use, with an **owner**, a **tier**, the **next review date** and the **status of its lifecycle records**. Include:

- systems you build;
- AI features switched on inside products you already use (CRM, ticketing, office suites, code hosts);
- AI tools staff use directly;
- agents and MCP servers connected to your systems.

The intake (Chapter 11) creates the entry; P10 (Chapter 27) keeps it current. **Discovery is the hard part**, because shadow AI does not register itself. Look at:

- **expense reports and corporate card data** (AI subscriptions);
- **API gateway and proxy logs** (calls to model providers);
- **SaaS admin consoles** (AI features switched on);
- **browser extensions** and endpoint inventories;
- **identity provider logs** (OAuth grants to AI applications).

A deployed system missing from the inventory is a finding (G4), and usually the first item on the board page.

### Risk appetite in operational terms

"We have a low appetite for AI risk" cannot be enforced. Translate it into thresholds the gates check:

| Appetite statement | Operational rule |
|---|---|
| "Autonomy only where we can watch it" | T3 only with a third signer from security; T3 requires HITL assurance and rollback |
| "We must be confident in critical decisions" | P1 recall lower bound ≥ 0.80 (T1), 0.90 (T2), 0.95 (T3) |
| "Some harms are never acceptable" | Threat model and release profile never risk-acceptable; no acceptance on Critical harms |
| "Exceptions are temporary" | Risk acceptances at most 90 days, signed by a named non-owner |
| "Business units own their AI" | Which tiers each business unit may deploy without council approval |

### The policy set

Four policies cover most organisations:

1. **AI acceptable-use policy**: for staff using AI tools (what data may go in, which tools are approved, how to report problems).
2. **AI development policy**: this lifecycle (intake, tiers, gates, records).
3. **Third-party AI policy**: vendor questions (evaluation evidence, data terms, Chapter 16's and 18's vendor packs), MCP admission (Chapter 8).
4. **Incident annex**: the AI section of the incident-response plan (Chapter 26).

### Board reporting and investment

**One page per quarter**, generated from records rather than written from memory:

- the inventory count by tier, and the systems not yet registered;
- release decisions (GO, CONDITIONAL GO, NO-GO, PRACTICE\_PASS), open Critical blockers and expiring acceptances;
- incidents, overdue reviews and drift alerts;
- regulatory milestones in the next two quarters.

**Investment: fund the gates before the use cases.** The evaluation harness, the identity broker, the model gateway and the evidence pipeline are shared platform costs that make every later AI project cheaper and faster to approve. Organisations that fund use cases first end up building the same controls badly, several times.

::: tryit
Name the person in your organisation who would be paged if an AI system started disclosing personal data tonight, and the person who can approve turning it back on. If you cannot name both, the RACI is the first piece of work.
:::

## Practical demonstration

### Step 1: Check a RACI

```python
from solutions import ch30
ch30.q1_raci()
# {'bad': ['G2 approve_release: nobody is Responsible',
#          'G1 write_threat_model: needs exactly one Accountable role, has 0',
#          "G3 approve_release and build_system share ['eng']: separation of duties"],
#  'good': []}
```

### Step 2: Find inventory gaps

```python
ch30.q2_inventory()
# ['G4 SYS-06: deployed but not in the AI inventory', 'G6 SYS-01A: review overdue']
```

### Step 3: Appetite and the board page

```python
ch30.q3_appetite()
# {'max_tier_without_third_signer': 'T2', 'p1_recall_lb': {'T1': 0.8, 'T2': 0.9, 'T3': 0.95},
#  'never_risk_accept': ['p7.threat_model', 'p8.release_profile'], 'max_acceptance_days': 90}
ch30.q4_board()
# {'systems_by_tier': {'T2': 2}, 'unregistered': ['SYS-06'],
#  'release_decisions': {'SYS-01A': 'PRACTICE_PASS', 'SYS-02': 'NO_GO'},
#  'open_critical_blockers': {'SYS-02': ['HM-03']}, 'overdue_reviews': ['SYS-01A']}
```

### The checks, annotated

From `code/aidlc/governance.py`.

```python
SOD = [("approve_release", "build_system"), ("approve_risk_acceptance", "own_system"),
       ("review_threat_model", "write_threat_model")]                          # (1)

def check_raci(raci: dict) -> list[str]:
    f = []
    for act, roles in raci.items():
        a = [r for r, v in roles.items() if "A" in v]
        if len(a) != 1:                                                        # (2) G1
            f.append(f"G1 {act}: needs exactly one Accountable role, has {len(a)}")
        if not any("R" in v for v in roles.values()):                          # (3) G2
            f.append(f"G2 {act}: nobody is Responsible")
    for x, y in SOD:
        if x in raci and y in raci:
            ax = {r for r, v in raci[x].items() if "A" in v or "R" in v}
            ay = {r for r, v in raci[y].items() if "A" in v or "R" in v}
            if ax & ay:                                                        # (4) G3
                f.append(f"G3 {x} and {y} share {sorted(ax & ay)}: separation of duties")
    return f

def check_inventory(deployed: set, inventory: list[dict], today: int) -> list[str]:
    f, listed = [], {i["system"] for i in inventory}
    f += [f"G4 {s}: deployed but not in the AI inventory"
          for s in sorted(deployed - listed)]                                  # (5) G4
    for i in inventory:
        for k in ("owner", "tier", "next_review"):
            if not i.get(k):
                f.append(f"G5 {i['system']}: missing {k}")
        if i.get("next_review") and i["next_review"] < today:
            f.append(f"G6 {i['system']}: review overdue")                      # (6) G6
    return f
```

1. The separated pairs are data; add your own (for example "operate the model gateway" and "approve spend caps").
2. **G1**: exactly one Accountable; zero means nobody owns it, two means nobody does.
3. **G2**: someone must actually do the work.
4. **G3**: any role that is Accountable or Responsible on both sides of a pair breaks separation.
5. **G4**: `deployed` comes from discovery (gateway logs, admin consoles), not from the inventory itself, the same principle as Chapter 24's system of record.
6. **G6**: overdue reviews are findings, reported to the council and the board.

::: troubleshoot
- **G1 with zero Accountable on an activity you thought was owned**: the RACI says "R" where it means "RA"; make accountability explicit.
- **G3 on roles that are genuinely separate people**: the RACI uses team names; split the team role into the individual roles that do each activity.
- **G4 for a system that "is not AI"**: if it calls a model provider, it is in scope; register it at the lowest applicable tier.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Policies without owners | Nobody enforces them | RACI with one Accountable per activity |
| Builders approving their own releases | No independent judgement | Separation of duties, checked in code |
| Inventory from self-declaration only | Shadow AI is invisible | Discovery from spend, gateways, consoles, extensions |
| Appetite as adjectives | Unenforceable | Thresholds the gates check |
| Board slides written from memory | Optimistic and inconsistent | One page generated from records |
| Funding use cases before platform controls | Controls rebuilt badly per project | Fund the gates first |
| Ignoring vendor AI features | Risk without review (Rite Aid's vendor questions) | Third-party AI policy and inventory |

## Security, privacy and governance

- **The independent reviewer** (R7 in Chapter 20) is an operating-model role. Name it, or every "mitigated" stays author-assessed.
- **ISO/IEC 42001 clauses** on leadership (5), roles and responsibilities (5.3), and management review (9.3) are met by this structure; cite the clause numbers from the standard you hold.
- **NIST AI RMF GOVERN** outcomes (policies, accountability, workforce, third-party risk) map onto the council, RACI and policy set (Chapter 29).
- **Reviewer and inventory data** may include personal data about employees; handle it under your privacy programme.

**Running example.** Across SYS-01A, SYS-02 and SYS-06, the council sets T2 as the highest tier allowed without a third signer, assigns the security architecture team as second-line reviewer, and reports quarterly. Gateway logs show SYS-06 calling a model provider although it was never registered: G4 becomes the first item on the board page, and the SOC copilot enters intake the following week.

::: foryou
**CISO or DPO:** own the board page and the inventory's completeness; discovery is a standing activity, not a project. **Security architect:** provide the second-line review function and the shared platform controls the council funds. **Engineer:** register what you build, and expect someone else to approve it. **Auditor:** test the gates (submit an unbound record and see it refused), sample the RACI for separation, and reconcile the inventory with gateway logs.
:::

## Enterprise use case

**Operating-model diagnostic (two hours).**

1. Fill the RACI for the ten phases with the client and run the separation-of-duties check.
2. Reconcile the AI inventory with expense data, gateway logs and SaaS admin consoles; count gaps.
3. Translate the stated risk appetite into five gate thresholds.
4. Draft the first board page from whatever records exist.

The diagnostic usually ends with three deliverables: a corrected RACI, a list of unregistered AI, and a board page whose gaps are themselves the roadmap.

## Key takeaways

- Governance fails on missing owners, not missing policies.
- One Accountable per activity; separation of duties checked in code.
- The inventory includes vendor-embedded AI; discovery is continuous.
- Risk appetite becomes thresholds the gates enforce.
- The board gets one honest page, generated from records; fund the gates before the use cases.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch30.py`; answers and hints are in Appendix D._

1. **[P, 20 min]** Fill the RACI for P7 and P8 in your organisation and run `check_raci`. Where does separation of duties fail?
2. **[C, 5 min]** Name three places to discover unregistered AI in an enterprise.
3. **[D, 15 min]** Translate "moderate risk appetite" into three gate thresholds.
4. **[E, 15 min]** Generate the first board page for the three running examples with `board_page`. What is the first item, and why?
5. **[D, 15 min]** Using the Rite Aid failures, write the five questions your third-party AI policy would ask a vendor of a biometric or decision-making system.
6. **[P, 30 min]** Reconcile your AI inventory with one discovery source (gateway logs or expense data). How many systems were missing?

## Further reading

_All links checked on 20 December 2026._

- US Federal Trade Commission, "Rite Aid Banned from Using AI Facial Recognition After FTC Says Retailer Deployed Technology without Reasonable Safeguards", 19 December 2023 (ftc.gov).
- Institute of Internal Auditors, *The IIA's Three Lines Model*, 2020 (theiia.org).
- ISO/IEC 42001:2023, clauses 5 and 9.3 (iso.org).
- NIST, *AI RMF 1.0*, GOVERN function (nist.gov/itl/ai-risk-management-framework).
