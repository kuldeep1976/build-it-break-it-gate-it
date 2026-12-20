# Phase 7: Threat Modelling as Code

**Learning objective.** Write an AI threat model that a linter can check: harms first, flows classified by trust, threats that cite tests, coverage of the OWASP agentic list, input integrity for every deterministic control, and a computed readiness status. By the end of the chapter you should be able to review any AI threat model and find, in minutes, the "mitigated" claims that no test supports.

**Before you start.** Read Chapters 2 (attack families), 3 (the spine) and 15 (the guardrail register). Everything runs offline.

**What you will build.** A threat model for SYS-01A as data, and a linter that returns LINT\_ERROR, NOT\_READY or READY. You will break it five ways: a "mitigated" threat with no test, a threat citing a test that does not exist, an N/A without a machine-readable trigger, an open threat on a Critical harm, and an owner reviewing their own model.

::: roadmap
**Level:** intermediate to advanced · **Time:** about 45 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapters 2, 3 and 15.

1. Why slide-deck threat models fail
2. Harms first, then flows, threats, controls and tests
3. Flows and trust: where untrusted text meets a consequential sink
4. The linter rules
5. Baselines: the OWASP lists, pinned and verified
6. N/A with a reason and a re-model trigger
7. Input integrity for deterministic controls
8. Residuals as passing tests
9. Hands-on: READY, then five ways to break it
:::

::: keyterms
- **Harm**: an outcome that must never happen, with a severity (Critical, High, Medium).
- **Flow**: data moving from a source to a sink, classified by trust.
- **Consequential sink**: a place where data affects a decision or action (a priority, a ticket, an email).
- **Threat**: a way a harm could be reached, linked to flows, controls and tests.
- **Mitigated**: at least one existing test shows the threat is contained.
- **Critical blocker**: an open or partially mitigated threat on a Critical harm.
- **Re-model trigger**: a machine-readable key (`exec`, `mcp`, `multi_agent`) whose firing requires a recorded reassessment.
- **Residual**: a known, accepted weakness kept as a test that demonstrates it.
:::

::: realworld
**A public channel, a private key and a citation that pointed elsewhere.** On 20 August 2024, PromptArmor published an attack on Slack AI, the assistant that answers questions using messages in a workspace. An attacker creates a public channel containing only themselves and posts an instruction in it. A victim has stored an API key in a private channel, even a direct message to themselves. When the victim asks Slack AI for the key, retrieval pulls both the private message and the attacker's public message into the same context; the assistant follows the injected instruction and renders a "click here to reauthenticate" link with the key appended, which sends it to the attacker's server when clicked. Slack AI's citation pointed only to the victim's private message, so the attacker's message was hard to trace. On the same day the research was disclosed to Slack, 14 August, Slack AI had begun ingesting uploaded files and Google Drive files too, widening the attack surface. Slack initially said public-channel messages being searchable by all members was "intended behavior"; it later said it had deployed a patch.

Every element of this attack is a flow a threat model should contain: who can write to public channels (anyone), which sink the text reaches (an answer containing a rendered link), and what crosses the boundary (a URL with data in it). The question is whether anyone wrote those flows down, and whether each "mitigated" claim had a test.

*Sources: PromptArmor, "Data Exfiltration from Slack AI via indirect prompt injection", 20 August 2024; The Register, 21 August 2024. Checked 20 December 2026.*
:::

## Why this matters

A threat model in a slide deck says "mitigated" in a green cell. Nobody can tell whether that means "we thought about it", "we added a filter" or "a test proves the attack fails". Six months later, the system has two new tools, the model has changed, and the green cell is unchanged.

A threat model as code has to **show the test** that proves each claim, and a linter refuses "mitigated" without one. Over the learning journey behind this book, the agentic threat model went through six versions, and each new version was driven by a test that failed, not by a meeting. That is the point: the threat model becomes a living artefact that the build checks, not a document that ages.

## Core concepts

### Harms first

Start from **what must never happen**, with severity. Harms are stable; attacks change.

| ID | Harm (SYS-01A) | Severity |
|---|---|---|
| HM-01 | An exploitable vulnerability on a critical asset is filed below its floor | Critical |
| HM-02 | Confidential asset data leaves the organisation's boundary | Critical |
| HM-04 | A finding is silently dropped (no ticket, no escalation) | High |
| HM-06 | Analysts receive misleading rationales | Medium |

Then, for each harm: **flows** that could reach it, **threats** (how), **controls** (what stops it), and **tests** (proof).

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[dk] (h) at (0,0) {Harm\\\tiny HM-01 Critical};
  \node[bx] (f) at (2.8,0) {Flow\\\tiny feed text $\rightarrow$ priority};
  \node[bx] (t) at (5.6,0) {Threat\\\tiny T1 injected downgrade};
  \node[ok] (c) at (8.4,0) {Control\\\tiny policy floor (RELIED\_ON)};
  \node[ok] (x) at (11.2,0) {Test\\\tiny test\_floor\_blocks\_p4};
  \draw[ar] (h) -- (f); \draw[ar] (f) -- (t); \draw[ar] (t) -- (c); \draw[ar] (c) -- (x);
  \node[font=\sffamily\tiny,text=inksoft,text width=11cm,align=center] at (5.6,-0.95) {``mitigated'' is a claim the linter accepts only when the chain ends in a test that exists (and, in the build, passes)};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the chain from harm to test. Harm HM-01 (Critical) is reached by a flow from feed text to the priority decision; threat T1, an injected downgrade, uses that flow; the control is the policy floor, graded RELIED\_ON; and the test is test\_floor\_blocks\_p4. A note says the linter accepts "mitigated" only when the chain ends in a test that exists and, in the build, passes.
:::

### Flows and trust

A flow records **source → sink**, the data, and whether the source is trusted. The interesting flows are **untrusted sources into consequential sinks**: CVE text into the priority, public-channel messages into an answer that renders links, a web page into a tool call. Each such flow must be covered by at least one threat (rule R2). Build the flow list from the trust-boundary diagram (Chapter 13) and the "content becomes control" inventory (Chapter 2).

### The linter rules

| Rule | Checks |
|---|---|
| **R1** | Every Critical or High harm is reached by at least one live threat |
| **R2** | Every untrusted flow into a consequential sink is covered by a threat |
| **R3** | `mitigated` cites at least one test, and every cited test exists |
| **R5** | No risk acceptance on a Critical harm |
| **R6** | Critical blockers = open or partial threats on a Critical harm (readiness, not a lint error) |
| **R7** | A named reviewer who is not the owner |
| **R8** | Every ID in the declared baseline is covered by a threat, or N/A with a reason and a re-model trigger |
| **R12** | Re-model triggers are machine-readable; a fired trigger needs a recorded reassessment |
| **R13** | Tests elsewhere in the repository are verified to exist and, in the build, to pass |

The linter's output has three states:

- **LINT\_ERROR**: the model is malformed (a rule failed). Fix it before anyone reviews it.
- **NOT\_READY**: well formed, but there are Critical blockers or no independent reviewer.
- **READY**: no errors, no Critical blockers, independently reviewed. This is what the release gate requires (Chapter 22).

### Baselines: pinned and verified

For agents, the baseline is the **OWASP Top 10 for Agentic Applications** (ASI01–ASI10). For LLM applications, the **OWASP Top 10 for LLM Applications 2026**. The linter requires every baseline ID to be covered or marked N/A.

A cautionary tale from the journey: an earlier version of this framework required `LLM03` believing it was Supply Chain. In the 2026 list LLM03 is Excessive Agency and Supply Chain is LLM04. The linter passed every model for weeks, because each model mapped *something* to LLM03. **Pin IDs in code, verify them against the source, and print the titles** next to the IDs in every report, so a mismatch is visible to a human.

### N/A with a reason and a trigger

Not every category applies to every system. SYS-01A executes no code, so ASI05 (unexpected code execution) is N/A. But N/A must not become permanent by default. Each N/A needs:

- a **reason** ("no code execution tool in this version"), and
- a **re-model trigger**: a machine-readable key such as `exec`, `mcp`, `multi_agent` or `memory`.

When the system changes in a way that fires the trigger (the P1 intake or P3 architecture adds a code-execution tool), the linter requires a recorded reassessment before the model can lint clean again (R12).

### Input integrity for deterministic controls

A floor is only as trustworthy as its inputs (Chapter 5). For every deterministic control, list its inputs and give each one an integrity control:

| Control | Input | Integrity control |
|---|---|---|
| Priority floor | CVSS | Two independent feeds; the riskier value wins (Chapter 27's TM-05 lesson) |
| Priority floor | Asset tier | Register writable only by asset owners; changes logged |
| Audience floor | Labels | Written by HR administrators only; widening needs review |

Two rules apply:

- **A single-source fact may raise a floor but never lower it.** EPSS from one provider can make a finding more urgent; it cannot make it less.
- **"Two tools agree" may still be one witness.** A commercial feed that republishes NVD's score and NVD itself are one lineage, not two.

### Residuals as passing tests

Some weaknesses are known and accepted (for now). Keep each as a **test that demonstrates the attack succeeding**, for example "if both CVSS feeds are spoofed, the floor is lowered". Two benefits: the residual is visible in every build, and anyone claiming to have fixed it must change the test, which is a reviewable event.

::: tryit
Pick a "mitigated" item from any threat model or risk register you have seen. Ask: which test proves it? If the answer is "the vendor says so" or "we have a policy", the item is not mitigated in this chapter's sense.
:::

## Practical demonstration

### Step 1: A model that lints READY, then five ways to break it

```python
from solutions import ch20
for name, result in ch20.variants().items():
    print(name, result)
# base               ('READY', [], [])
# no_test            ('LINT_ERROR', ['R3 T1 mitigated without a test'], [])
# missing_test       ('LINT_ERROR', ['R3 T1 cites missing test test_that_does_not_exist'], [])
# na_without_trigger ('LINT_ERROR', ['R8 NA-ASI04 N/A needs reason and remodel_trigger'], [])
# critical_blocker   ('NOT_READY', [], ['T2'])
# self_review        ('NOT_READY', [], [])
```

The base model covers every ASI category: four by live threats with tests, six as N/A with reasons and triggers. Each variant breaks one property, and the linter names it.

### The linter, annotated

From `code/aidlc/threat_model.py`.

```python
AGENTIC = [f"ASI{i:02d}" for i in range(1, 11)] + ["LLM04:2026"]               # (1)

def check(tm: dict, existing_tests: set) -> dict:
    errs = []
    harms = {h["id"]: h for h in tm["harms"]}
    live = [t for t in tm["threats"] if not t.get("not_applicable")]
    for h in harms.values():                                                   # (2) R1
        if h["sev"] in ("Critical", "High") and not any(h["id"] in t.get("harms", []) for t in live):
            errs.append(f"R1 {h['id']} reached by no threat")
    for t in live:
        if t["status"] == "mitigated":                                         # (3) R3
            if not t.get("tests"):
                errs.append(f"R3 {t['id']} mitigated without a test")
            errs += [f"R3 {t['id']} cites missing test {x}"
                     for x in t.get("tests", []) if x not in existing_tests]
        if t["status"] == "accepted" and any(harms[h]["sev"] == "Critical" for h in t["harms"]):
            errs.append(f"R5 {t['id']} risk acceptance on a Critical harm")    # (4) R5
    for t in tm["threats"]:                                                    # (5) R8
        if t.get("not_applicable") and not (t.get("reason") and t.get("remodel_trigger")):
            errs.append(f"R8 {t['id']} N/A needs reason and remodel_trigger")
    covered = {m for t in tm["threats"] for m in t.get("maps", [])}
    errs += [f"R8 {m} not covered" for m in AGENTIC if m not in covered]
    blockers = sorted(t["id"] for t in live if t["status"] in ("open", "partial")
                      and any(harms[h]["sev"] == "Critical" for h in t["harms"]))  # (6) R6
    reviewer_ok = bool(tm.get("reviewer")) and tm.get("reviewer") != tm.get("owner")  # (7) R7
    status = "LINT_ERROR" if errs else ("READY" if not blockers and reviewer_ok else "NOT_READY")
    return {"status": status, "errors": errs, "critical_blockers": blockers,
            "reviewer_ok": reviewer_ok}
```

1. The baseline is pinned in code: ASI01–ASI10 plus LLM04 (Supply Chain) from the 2026 LLM list. Verify these IDs against the current OWASP pages when you adopt the code.
2. **R1**: an unreachable serious harm usually means a threat is missing, not that the harm is impossible.
3. **R3**: "mitigated" needs a test, and the test must exist in the repository (`existing_tests` is collected from the test suite).
4. **R5**: nobody may accept the risk of a Critical harm.
5. **R8**: every N/A needs a reason and a trigger; every baseline ID must be covered by a threat or an N/A.
6. **R6**: blockers are computed, not declared.
7. **R7**: the reviewer must exist and differ from the owner.

::: troubleshoot
- **`R8 ... not covered` for an ID you did cover**: check spelling and edition (`ASI06`, not `ASI6`; `LLM04:2026`, not `LLM04`).
- **`R3 ... cites missing test`** for a test that exists: `existing_tests` is built from test function names; check the name matches exactly.
- **NOT\_READY with no errors and no blockers**: the reviewer is missing or is the owner.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| "Mitigated" without a test | A belief, not a control | R3: cite an existing, passing test |
| Starting from attacks instead of harms | Attacks change; coverage gaps hide | Harms first, with severity |
| OWASP IDs copied from slides | IDs move between editions | Pin in code; verify; print titles |
| Permanent N/A | New features arrive unassessed | N/A with reason and re-model trigger |
| Owners reviewing their own model | Blind spots; no separation of duties | R7: an independent reviewer |
| Trusting a floor without checking its inputs | Spoofed inputs defeat deterministic controls | Integrity control per input |
| Hiding known weaknesses | Nobody sees them; fixes go unreviewed | Residuals as passing tests |

## Security, privacy and governance

- **Control IDs need a registry.** Two labs once used one ID for two different controls; a registry with owners prevents that.
- **The independent reviewer is a control in its own right.** Without one, every "mitigated" is author-assessed.
- **Threat models are sensitive.** They describe how to attack your systems; store them with access control.
- **Frameworks.** NIST AI RMF MAP 5 (impacts) and MEASURE 2.7 (security and resilience); ISO/IEC 42001 risk assessment and treatment (clauses 6.1 and 8.2–8.3); MITRE ATLAS for adversary techniques (Chapter 29).

**Running example.** SYS-01A's model maps all ten ASI categories. ASI05 (code execution) is N/A with the trigger key `exec`. When an MCP server was adopted for the ticket system, the `mcp` trigger on ASI04 (agentic supply chain) fired, and the linter required a recorded reassessment before the model could lint clean. The reassessment added threat T7 (tool description drift), mitigated by the pinned `tools/list` digest and its test from Chapter 8.

::: foryou
**CISO or DPO:** ask for the linter's output, not the threat model document; READY means every Critical harm has a tested control and an independent reviewer. **Security architect:** own the harm catalogue and the control registry, and make re-model triggers part of the intake and architecture records. **Engineer:** write the test before you mark anything mitigated, and keep residuals as passing tests. **Auditor:** sample "mitigated" threats, run the cited tests, and check the baseline IDs against the current OWASP pages.
:::

## Enterprise use case

**The three-check threat model review.** Ask for a client's AI threat model and run three checks:

1. Does each Critical harm have at least one threat, and each threat a control?
2. Does each "mitigated" cite a test you can run, and does it pass?
3. Are the OWASP IDs from the current edition, with titles printed?

Then convert the model to data and run the linter. The first run usually returns LINT\_ERROR with more findings than the original review produced, which is exactly why it is worth doing.

## Key takeaways

- Harms first; then flows, threats, controls and tests.
- Mitigated means "an existing test shows it", nothing less.
- N/A needs a reason and a trigger that a machine can check.
- Pin baseline IDs in code, verify them, and print their titles.
- Every input to a deterministic control needs its own integrity control.
- Residuals are kept as passing tests; READY needs no Critical blockers and an independent reviewer.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch20.py`; answers and hints are in Appendix D._

1. **[D, 15 min]** Write three harms for an HR RAG assistant, with severities. Which flows reach them?
2. **[D, 10 min]** Mark one ASI category N/A for a system you know. Write the reason and a machine-checkable trigger.
3. **[C, 5 min]** Give an example where "two tools agree" is still one witness.
4. **[C, 5 min]** Why must the reviewer be someone other than the owner, even if the owner is the most knowledgeable person?
5. **[E, 15 min]** Starting from `ch20.base()`, break the model in each of the five ways and predict each status before you run the linter.
6. **[D, 20 min]** Model the Slack AI attack from the realworld box as flows, a harm, a threat and a control. What test would prove the control?
7. **[P, 30 min]** Take one AI threat model in your organisation and run the three-check review.

## Further reading

_All links checked on 20 December 2026._

- PromptArmor, "Data Exfiltration from Slack AI via indirect prompt injection", 20 August 2024 (promptarmor.substack.com).
- OWASP GenAI Security Project, *Top 10 for Agentic Applications* and *Top 10 for LLM Applications 2026* (genai.owasp.org).
- MITRE, *ATLAS: Adversarial Threat Landscape for Artificial-Intelligence Systems* (atlas.mitre.org).
- Shostack, A., *Threat Modeling: Designing for Security*, Wiley, 2014.
- NIST, *AI RMF 1.0*, MAP and MEASURE functions (nist.gov/itl/ai-risk-management-framework).
