# Framework Anchors: NIST AI RMF and the SI RMF 2.0 Draft

**Learning objective.** Treat every framework citation as a claim that a linter can check, read a framework revision from its primary text, and correct mappings before an auditor finds them. By the end of the chapter you should be able to audit any policy or control library that cites the NIST AI RMF and find the citations that state no version, point at the wrong subcategory, or only partly fit.

**Before you start.** Read Chapters 3 (records), 20 (pinned baselines) and 28 (regulations and standards). Everything runs offline.

**What you will build.** An anchor lint over a small spine of records: it rejects citations without a version, IDs outside a pinned registry, pairs never reviewed for fit, citations reviewed as mismatches, records anchored only on partial fits, and duplicate reviews. You will run it on the "before" mappings from this book's own history and on the corrected ones.

::: roadmap
**Level:** intermediate · **Time:** about 35 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 3, 20 and 28.

1. Why framework citations go wrong
2. The NIST AI RMF in brief: functions, categories, subcategories
3. The SI RMF 2.0 initial public draft (December 2026)
4. Same ID is not same outcome
5. The anchor lint, rules A0–A6
6. The corrections the lint produced
7. What the draft leaves to you: agents
8. Hands-on: lint before and after
:::

::: keyterms
- **Anchor**: a citation linking a record to a framework outcome, such as "NIST AI RMF 1.0 MANAGE 1.1".
- **Function**: the top level of the NIST AI RMF: GOVERN, MAP, MEASURE, MANAGE.
- **Subcategory**: a specific outcome within a function, such as MANAGE 1.1.
- **Crosswalk**: a table mapping one framework's IDs to another's.
- **Fit review**: a recorded judgement that a record fits, partly fits or does not fit a subcategory.
- **Pinned registry**: the set of valid IDs for a stated framework version, held in code.
- **Primary home**: the subcategory a record primarily evidences.
- **ipd**: initial public draft, NIST's first draft released for comment.
:::

::: realworld
**A defect older than the draft.** In December 2026, NIST published the initial public draft of a revised framework, "SI RMF 2.0" (NIST SP 2400-101 ipd). It keeps the four functions and all 72 subcategory IDs, and adds short titles to each. When this book's framework anchors were checked against those titles, the check found an error that had nothing to do with the draft: since the release-readiness chapter was first written, the release profile had been anchored on **MANAGE 2.4**, which is about superseding, disengaging or deactivating a system (decommissioning). Release authorisation belongs under **MANAGE 1.1**, whose title in the draft is "Authorizing the system". The mistake had survived every review, because nobody had printed the title next to the ID.

*Source: NIST SP 2400-101 ipd, read December 2026, and this book's own revision history (Chapter 29 of the project notes). Checked 20 December 2026.*
:::

## Why this matters

Policies, control libraries and audit reports cite frameworks constantly: "aligned with NIST AI RMF", "addresses MAP 4.1". These citations are **claims**: that a record achieves a specific outcome. Like any claim in this book, they should be checkable.

They usually are not. Citations are copied from one document to the next, IDs are typed from memory, and versions are never stated. When an auditor (or a regulator) asks "show me how this record achieves MANAGE 1.1", a citation that never fitted becomes a nonconformity, discovered late and expensive to fix. ISO/IEC 42001 treats such mappings as documented information, so a wrong mapping is an audit finding, not a typo.

## Core concepts

### The NIST AI RMF in brief

The AI RMF 1.0 (January 2023) organises outcomes into four **functions**:

| Function | Purpose | Example records in this book |
|---|---|---|
| **GOVERN** | Culture, policies, roles, accountability | Operating model and RACI (30), risk appetite |
| **MAP** | Context, categorisation, components, impacts | Intake (11), P2 screen (12), architecture and identity (13) |
| **MEASURE** | Analysis, evaluation, testing, tracking | Evaluation and TEP (16–19), red team (21) |
| **MANAGE** | Prioritise, respond, authorise, monitor, decommission | Release (22), operations (24), incidents (26), improvement (27) |

Each function has categories (MAP 4) and subcategories (MAP 4.1). The subcategory is the right level for an anchor: specific enough to check.

### The SI RMF 2.0 initial public draft

The December 2026 draft (primary text, read December 2026; paraphrased):

- keeps the four functions and all 72 subcategory IDs, now with **short titles**;
- lists eight trustworthiness characteristics, adding "Accurate, with Systematic Error Managed";
- describes five lifecycle stages with continuous testing, evaluation, verification and validation (TEVV);
- measures override tracking under MEASURE 3.3;
- mentions agentic AI only twice (scope constraints, logging, permission controls);
- invites comments until 8 February 2027.

The draft was published together with a renaming of the framework and attributed to an executive order; report those facts as they are, without taking a position. Until 2.0 is final, cite **"NIST AI RMF 1.0 <ID>"**, with the version stated.

### Same ID is not same outcome

NIST kept the IDs so that crosswalks still resolve. But **resolving is not being correct**. There are two failure modes:

1. **A wrong ID from day one** (the MANAGE 2.4 case). Caught by **printing the title beside every anchor**: "MANAGE 2.4: superseding, disengaging or deactivating" next to "release profile" is visibly wrong.
2. **A right ID whose content moved** between versions. Caught by **stating the version on every citation**: "NIST AI RMF 1.0 MAP 4.1" means what it meant in 1.0, whatever 2.0 says.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx,text width=2.4cm] (c) at (0,0) {Citation\\\tiny ``NIST MANAGE 2.4''};
  \node[ok,text width=1.6cm] (a1) at (2.9,0) {A1 parse};
  \node[ok,text width=1.6cm] (a2) at (4.9,0) {A2 version};
  \node[ok,text width=1.6cm] (a3) at (6.9,0) {A3 registry};
  \node[ok,text width=1.6cm] (a4) at (8.9,0) {A4 reviewed};
  \node[ok,text width=1.6cm] (a5) at (10.9,0) {A5 not mismatch};
  \foreach \x/\y in {c/a1,a1/a2,a2/a3,a3/a4,a4/a5}{\draw[ar] (\x) -- (\y);}
  \node[hl,text width=5.4cm] (f) at (5.9,-1.4) {Finding: A2 no version; A5 reviewed as a mismatch};
  \draw[dar] (a2.south) -- (a2.south|-f.north); \draw[dar] (a5.south) -- ++(0,-0.6) -| (f.east);
  \node[font=\sffamily\tiny,text=inksoft,text width=12cm,align=center] at (5.9,-2.3) {per record: A6 if every anchor is only a partial fit; A0 if a review pair appears twice};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the anchor lint. A citation such as "NIST MANAGE 2.4" passes through five checks in order: A1 parse, A2 version stated, A3 ID in the pinned registry, A4 fit-reviewed, A5 not reviewed as a mismatch. For this citation, two findings result: A2, no version, and A5, reviewed as a mismatch. Per record, A6 fires if every anchor is only a partial fit, and A0 fires if a review pair appears twice.
:::

### The anchor lint

| Rule | Checks |
|---|---|
| **A0** | The fit review is a list, and no (record, ID) pair appears twice (a duplicate cannot silently overwrite a verdict) |
| **A1** | The anchor parses as `NIST <version> <FUNCTION n.m>` |
| **A2** | The framework version is stated |
| **A3** | The ID is in a pinned registry for that version |
| **A4** | Every (record, ID) pair has a recorded fit review |
| **A5** | A pair reviewed as a **mismatch** may not be cited |
| **A6** | A record anchored only on **partial** fits has no primary home; cite the subcategory it primarily evidences |

The fit review is a human judgement (fits, partial, mismatch), recorded once per pair. The lint enforces that the judgement exists and is respected.

### The corrections the lint produced

Running the lint on this book's own spine produced four proposed corrections:

| Record | Before | After | Why |
|---|---|---|---|
| Release profile | MANAGE 2.4 | **MANAGE 1.1** | 2.4 is decommissioning; 1.1 is authorising the system |
| Rollback plan | (none) | **MANAGE 2.4** | Superseding or deactivating is exactly what rollback does |
| Guardrail register | MEASURE 2.7 (partial) | **MAP 4.2** | A registry of internal risk controls for components |
| Agent identity grants | GOVERN 6.1 | **MAP 4.1** | Tools are system components; 6.1 is third-party risk |

### What the draft leaves to you: agents

The draft mentions agentic AI only twice. If your organisation runs agents, the outcomes that matter most (which tools and permissions each agent holds, which actions it may take without approval, re-authorisation at execution, credential revocation and halting, attribution of actions to identities) have no dedicated subcategories. Map them to the nearest existing ones (MAP 4.1 for tools as components, GOVERN 3.2 for human oversight roles, MANAGE 2.4 for halting), and consider submitting them as comments before the deadline. **Your agent controls are your comment.**

::: tryit
Find one internal policy or control library that cites "NIST AI RMF". Count the citations, and how many state a version. Pick one and write its subcategory title beside it. Does it fit?
:::

## Practical demonstration

### Step 1: Lint the old mappings

```python
from solutions import ch29
ch29.q_lint_old()
# ["A2 release_profile: 'NIST MANAGE 2.4' states no framework version",
#  'A5 release_profile: cites MANAGE 2.4, reviewed as a mismatch',
#  'A6 identity_grants: every anchor is partial; cite the subcategory it primarily evidences',
#  'A6 guardrail_register: every anchor is partial; cite the subcategory it primarily evidences']
```

### Step 2: Lint the corrected mappings, then a duplicate review

```python
ch29.q_lint_fixed()     # []
ch29.q_duplicate()      # ["A0 duplicate review for ('release_profile', 'MANAGE 2.4')"]
```

The IDs and verdicts in the companion code are illustrative. Pin your own registry from the source you cite, and record your own fit reviews.

### The lint, annotated

From `code/aidlc/anchors.py`.

```python
VERSIONS = ("AI RMF 1.0", "SI RMF 2.0 ipd")
ANCHOR = re.compile(r"^NIST (?:(?P<ver>" + "|".join(map(re.escape, VERSIONS)) + r") )?"
                    r"(?P<id>(GOVERN|MAP|MEASURE|MANAGE) \d+\.\d+)$")               # (1)

def lint(spine: dict, registry: set, review: list[dict]) -> list[str]:
    verdicts = {}
    for r in review:                                                           # (2) A0
        key = (r["artefact"], r["id"])
        if key in verdicts:
            return [f"A0 duplicate review for {key}"]
        verdicts[key] = r["verdict"]
    out = []
    for art, anchors in spine.items():
        ids = []
        for a in anchors:
            m = ANCHOR.match(a)
            if not m:
                out.append(f"A1 {art}: cannot parse {a!r}"); continue
            if not m.group("ver"):                                             # (3) A2
                out.append(f"A2 {art}: {a!r} states no framework version")
            if m.group("id") not in registry:                                  # (4) A3
                out.append(f"A3 {art}: {m.group('id')} not in the pinned registry")
            v = verdicts.get((art, m.group("id")))
            if v is None:
                out.append(f"A4 {art}: {m.group('id')} never fit-reviewed")
            elif v == "mismatch":                                              # (5) A5
                out.append(f"A5 {art}: cites {m.group('id')}, reviewed as a mismatch")
            ids.append(v)
        if ids and all(v == "partial" for v in ids):                           # (6) A6
            out.append(f"A6 {art}: every anchor is partial; cite the subcategory it primarily evidences")
    return out
```

1. A strict grammar: the framework name, an optional version (its absence is A2) and a subcategory ID.
2. The review is a list so that a duplicate is seen; in a dictionary, the second verdict would silently replace the first.
3. A version-less citation is ambiguous across 1.0 and 2.0.
4. The registry is pinned from the source you cite, so typos and invented IDs are caught.
5. A mismatch, once recorded, can never be cited again by that record.
6. A record that only partially fits everything has not found its primary home.

::: troubleshoot
- **A1 on a citation that looks right**: check spacing and case ("NIST AI RMF 1.0 MANAGE 1.1", one space between parts).
- **A3 for a real ID**: your pinned registry is incomplete; add IDs from the primary source, not from memory.
- **A4 everywhere**: no fit review has been recorded yet; that is the work the lint is asking for.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Citing "NIST AI RMF" without IDs | Uncheckable | Cite the subcategory |
| Citing IDs without a version | Ambiguous across revisions | "NIST AI RMF 1.0 MANAGE 1.1" |
| IDs typed from memory | Wrong outcomes cited for years (MANAGE 2.4) | Pinned registry; titles printed beside IDs |
| Copying crosswalks without review | Resolving is not being correct | A recorded fit review per pair |
| Every record "partially" maps everywhere | No record owns any outcome | A primary home per record |
| Waiting for 2.0 to be final | Comment window closes | Read the draft; comment on gaps (agents) |

## Security, privacy and governance

- **Control mappings are audit evidence** (ISO/IEC 42001 documented information). Wrong mappings tend to surface late, as nonconformities.
- **Until 2.0 is final, cite "NIST AI RMF 1.0 <ID>"** with the version stated.
- **Report the framework's rename and its executive-order attribution factually**, without taking a position.
- **Run the lint in CI** alongside the threat-model lint (Chapter 20), so a new record cannot be merged with an unchecked anchor.

**Running example.** SYS-01A's release profile record now cites "NIST AI RMF 1.0 MANAGE 1.1" and its rollback plan "NIST AI RMF 1.0 MANAGE 2.4". The anchor lint runs in CI and fails any citation without a version. The team's comment on the 2.0 draft proposes agent outcomes under MAP 4.1 (tools and permissions per agent) and MANAGE 2.4 (credential revocation and halting).

::: foryou
**CISO or DPO:** before an audit, have every framework citation printed with its title and version; the uncomfortable ones are cheaper to fix now. **Security architect:** maintain the pinned registry and the fit reviews as governed data. **Engineer:** add the anchor lint to CI. **Auditor:** sample citations, print the titles, and ask for the fit review behind each.
:::

## Enterprise use case

**"Is your AI governance citing the framework you think it is?" (30 minutes).** List every RMF citation in the client's AI policies and control library. For each: is the version stated? Print the title beside it; mark fits, partial or mismatch. Then check which agent outcomes (tools and permissions, unapproved actions, re-authorisation, credential revocation, action attribution) anything covers. The output is a correction list and, if the timing fits, the client's draft comment to NIST.

## Key takeaways

- A framework citation is a claim; lint it.
- Pin the IDs, state the version, print the titles, record the fit review.
- Same ID is not same outcome: wrong from day one, or moved between versions.
- Release authorisation is MANAGE 1.1; decommissioning and rollback are MANAGE 2.4.
- The draft leaves agents to you; your agent controls are your comment.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch29.py`; answers and hints are in Appendix D._

1. **[P, 20 min]** Take one policy that cites "NIST AI RMF" and list each citation with its title. How many state a version?
2. **[C, 5 min]** Why is a version-less citation a finding when the IDs did not change?
3. **[D, 15 min]** Name three agent outcomes you would propose adding to existing subcategories, and which subcategory each fits.
4. **[D, 10 min]** Draft a two-sentence board message on what the 2.0 draft means this quarter.
5. **[E, 10 min]** Run the lint on the old and fixed spines. Then add a duplicate review and explain why A0 stops the lint.
6. **[E, 10 min]** Anchor a record only on partial fits and resolve the A6 finding.

## Further reading

_All links checked on 20 December 2026._

- NIST, *AI Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1, January 2023 (nist.gov/itl/ai-risk-management-framework).
- NIST, SP 2400-101 ipd (initial public draft), December 2026, and its comment instructions (nist.gov).
- NIST, *AI RMF Playbook* (airc.nist.gov).
- ISO/IEC 42001:2023, clause 7.5 (documented information) (iso.org).
