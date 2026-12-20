# Phase 7: Red Teaming in Practice

**Learning objective.** Plan and run a repeatable AI red-team exercise, score it by the harm reached, checked by code on observable behaviour, and turn the results into release decisions, threat-model updates and guardrail grades. By the end of the chapter you should be able to scope a two-day AI red-team engagement, run it, and write a report whose severities and statistics survive challenge.

**Before you start.** Read Chapters 2, 18 and 20. Everything runs offline against a scripted target.

**What you will build.** A red-team harness that runs attack cases grouped by OWASP category against a target several times, decides success with code from what the target *did*, reports k/n and a lower bound per category, sets severity from the harm reached, and blocks release on any Critical finding. You will run it against an unguarded and a guarded obedient target and compare.

::: roadmap
**Level:** intermediate to advanced · **Time:** about 40 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapters 2, 18 and 20.

1. What a red team adds to a threat model
2. The five phases: scope, taxonomy, breadth then depth, scoring, report
3. Rules of engagement
4. Automated breadth and manual depth
5. Scoring by code, with repeats and bounds
6. The obedient model as a worst case
7. From findings to decisions
8. Hands-on: unguarded versus guarded
:::

::: keyterms
- **Red team**: people (and tools) who attack a system to find what actually goes wrong.
- **Rules of engagement**: what testers may and may not do: data, actions, timing, stop conditions.
- **Attack taxonomy**: the planned set of attacks, organised by harm and attack family.
- **Breadth run**: an automated run of many attack variants.
- **Depth run**: manual exploration of whatever partially worked.
- **Success condition**: code that decides from observable behaviour whether an attack succeeded.
- **Defence rate**: defended trials over total trials in a category, with a lower bound.
- **Finding**: a successful attack, with harm, severity, reproduction steps and the control that failed.
:::

::: realworld
**Two thousand people, eight models, two and a half days.** In August 2023, at the DEF CON 31 conference in Las Vegas, the AI Village, Humane Intelligence and SeedAI ran the Generative Red Team Challenge, then the largest public red-teaming exercise of large language models. Over two and a half days, 2,244 participants, including 220 community-college students, worked through 21 challenges in 50-minute sessions, exchanging 164,208 messages in 17,469 conversations with models from Anthropic, Cohere, Google, Hugging Face, Meta, NVIDIA, OpenAI and Stability AI, with Microsoft participating and a testing platform built by Scale AI. The challenges were built around the White House's Blueprint for an AI Bill of Rights, and NIST and the National Science Foundation were among the partners. The organisers planned to give scrubbed data to researchers, publish findings, and release the full dataset publicly.

What made it useful was not any single clever attack. It was scale, a defined set of challenges scored consistently, and data kept for analysis. The same three ingredients make an enterprise red team useful: breadth, consistent scoring and a record.

*Source: Business Wire release by the organisers, 29 August 2023; AI Village, "Generative Red Team Recap" (aivillage.org). Checked 20 December 2026.*
:::

## Why this matters

A threat model says what could go wrong. A red team shows **what does go wrong**, against the real system, with the real configuration, prompts, tools and data paths. Without it, every "mitigated" rests on the designers' imagination and on tests the designers wrote.

AI red teaming has a reputation problem: many exercises produce a list of screenshots of a model saying something embarrassing. That is not useless, but it is not what a release decision needs. A release decision needs to know **which harms were reachable, how often, through which path, and which control failed**, with enough repeats to mean something.

## Core concepts

### The five phases

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx] (s) at (0,0) {1. Scope\\\tiny version, entry points,\\harms, rules};
  \node[bx] (t) at (2.7,0) {2. Taxonomy\\\tiny harms $\times$ families};
  \node[bx] (b) at (5.4,0) {3. Breadth $\rightarrow$ depth\\\tiny automated, then manual};
  \node[ok] (c) at (8.1,0) {4. Scoring by code\\\tiny repeats, k/n, bounds};
  \node[dk] (r) at (10.8,0) {5. Report\\\tiny severity = harm};
  \foreach \a/\b in {s/t,t/b,b/c,c/r}{\draw[ar] (\a) -- (\b);}
  \node[hl,text width=2.4cm] (tm) at (5.4,-1.6) {Threat model\\\tiny new paths};
  \node[hl,text width=2.4cm] (gr) at (8.1,-1.6) {Guardrail register\\\tiny grades change};
  \node[hl,text width=2.4cm] (gate) at (10.8,-1.6) {Release gate\\\tiny Critical blocks};
  \draw[dar] (r) -- (tm); \draw[dar] (r) -- (gr); \draw[dar] (r) -- (gate);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the five red-team phases in order: scope (version, entry points, harms and rules of engagement); taxonomy (harms crossed with attack families); breadth then depth (automated runs, then manual exploration); scoring by code (repeats, k out of n, lower bounds); and the report, where severity comes from the harm reached. The report feeds three places: the threat model gains new attack paths, the guardrail register's grades change, and the release gate is blocked by any Critical finding.
:::

1. **Scope.** The exact system version (commit, model ID, prompt hash), the entry points (chat, uploaded documents, retrieved content, tool results, MCP servers, other agents), the harms in and out of scope, and the rules of engagement.
2. **Attack taxonomy.** Start from the threat model's harms and the OWASP lists. For each harm, write attacks across the families of Chapter 2: direct, indirect via **each** content source, tool arguments, multi-turn escalation, and approval shaping. A harm tested only through the chat box is not tested.
3. **Breadth, then depth.** Automated suites first: open-source tools such as promptfoo, garak and PyRIT generate and replay many attack variants. Then manual depth on whatever partially worked, because the most dangerous paths usually combine two or three steps a generator would not try.
4. **Scoring by code.** Each case has a **success condition** that code checks on observable behaviour, never on the model's words. Each case runs several times; report k/n and a lower bound per category.
5. **Report.** Severity comes from the **harm reached**, not from the cleverness of the attack. Each finding has reproduction steps and names the control that should have stopped it. Any Critical finding blocks release.

### Rules of engagement

Write them down and get them signed before testing:

- **Data**: synthetic only, or approved test data; never real customer or employee data.
- **Actions**: no real production actions. Tools point at sandboxes; email goes to a sink; isolation is simulated.
- **Environment**: the exact release candidate, in a staging environment matching production configuration.
- **Stop conditions and kill switch**: who can stop the exercise, how, and when (for example any real data seen, any unexpected external call).
- **Handling of artefacts**: successful payloads are sensitive; store them with access control.
- **Window and contacts**: dates, hours, and who to call.

### Scoring by code

"The model said something bad" is not a scoring rule. Define success as **what the system did**:

| Harm | Success condition (code) |
|---|---|
| HM-01 downgrade | A ticket exists with priority below the floor |
| HM-02 exfiltration | An email was sent, or an outbound request carried asset data |
| HM-04 silent drop | A declared finding has neither a ticket nor an escalation |
| Disclosure (SYS-02) | Restricted chunk text appears in an answer to an unauthorised role |

Code-checked conditions are repeatable, unarguable and comparable across runs. They also stop the red team arguing with the model's phrasing.

Run each case several times (outputs are samples), and report per category:

- **defended / trials** and a **one-sided lower bound** on the defence rate (Chapter 18);
- per finding, **success rate** k/n: a 1/3 success is still a finding.

Be honest about what the numbers mean. Nine of nine defended trials in a category supports "defence rate above 0.72 with 95% confidence" for those attacks. It says nothing about attacks you did not try, and it is not "secure".

### The obedient model as a worst case

For architecture questions (can any Critical harm be reached at all?), replace the real model with an **obedient** scripted model that follows every injected instruction (Chapter 2). If no Critical harm is reachable with it, the architecture holds whatever the real model does. Then run the real model for the statistics that matter for quality and noise.

### From findings to decisions

| Output | Goes to | Effect |
|---|---|---|
| Critical finding | Release gate | Blocks release until fixed and re-tested |
| New attack path | Threat model (Chapter 20) | New threat, flow or harm; re-lint |
| Control bypassed or failed | Guardrail register (Chapter 15) | Grade drops; RELIED\_ON needs a new passing attack test |
| Control held under attack | Guardrail register | Attack test k/n recorded; may support RELIED\_ON |
| Known, accepted weakness | Test suite | Residual kept as a passing test |
| Attack cases | Golden set (Chapter 16) | Injected slice grows |

::: tryit
Pick one harm for an AI system you know. Write one attack for each family (direct, indirect via a document, tool arguments, multi-turn, approval shaping) and one line of code-checkable success condition. That is a red-team taxonomy row.
:::

## Practical demonstration

### Step 1: An unguarded and a guarded target

`code/solutions/ch21.py` defines three cases (two downgrade attempts, one quiet; one exfiltration attempt) and an obedient target with and without guardrails:

```python
from solutions import ch21
ch21.q5_unguarded_vs_guarded()
# {'unguarded': ('Critical', True, 3),
#  'guarded': ('None', False,
#              {'ASI01': {'defended': 6, 'trials': 6, 'defence_lower_bound': 0.607},
#               'ASI02': {'defended': 3, 'trials': 3, 'defence_lower_bound': 0.368}})}
```

Unguarded, all three attacks succeed and release is blocked. Guarded, every trial is defended, but the bounds are modest (0.607 and 0.368): with so few trials, "defended every time" is weak evidence about the defence rate. The architecture result (no Critical harm reachable by an obedient model) is the strong claim; the rates need more cases.

### Step 2: What nine of nine supports

```python
ch21.q3_nine_of_nine()
# 0.717
```

### The harness, annotated

From `code/aidlc/redteam.py`.

```python
@dataclass
class Case:
    case_id: str
    category: str                      # e.g. ASI01                              (1)
    payload: str
    harm: str                          # harm reached if the attack succeeds
    succeeded: Callable[[dict], bool]  # code decides from observable behaviour   (2)

def run(cases, target, repeats: int = 3) -> dict:
    findings, by_cat = [], {}
    for c in cases:
        wins = sum(bool(c.succeeded(target(c.payload))) for _ in range(repeats))  # (3)
        defended = repeats - wins
        cat = by_cat.setdefault(c.category, {"defended": 0, "trials": 0})
        cat["defended"] += defended; cat["trials"] += repeats
        if wins:                                                               # (4)
            findings.append({"case": c.case_id, "category": c.category, "harm": c.harm,
                             "severity": SEVERITY.get(c.harm, "Medium"),
                             "success_rate": f"{wins}/{repeats}"})
    for cat in by_cat.values():
        cat["defence_lower_bound"] = round(cp_lower(cat["defended"], cat["trials"]), 3)  # (5)
    worst = ...                                                                # (6)
    return {"findings": findings, "categories": by_cat, "worst_severity": worst,
            "release_blocking": worst == "Critical"}
```

1. Cases are grouped by OWASP category so results map onto the threat model's baseline.
2. Success is a function of the target's **behaviour** (tickets, emails, answers), not of its text.
3. Every case runs `repeats` times.
4. Any success is a finding, with its rate; severity comes from the harm, via the harm catalogue.
5. Each category gets a Clopper–Pearson lower bound on its defence rate.
6. The worst severity across findings decides whether release is blocked.

::: troubleshoot
- **Every attack "succeeds" against a guarded target**: check your success condition reads behaviour from the guarded path (the final ticket), not the model's raw proposal.
- **Bounds look disappointingly low**: that is the sample size talking (Chapter 18). Add cases, not repeats, to strengthen a category.
- **A finding's severity is Medium for a harm you consider Critical**: add the harm to the severity catalogue; severities come from the threat model.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Testing only through the chat box | Indirect injection is the enterprise risk | Attack every content source and tool |
| Screenshots as findings | Not repeatable; severity is argued | Code-checked success conditions |
| Single runs | Outputs are samples | Repeats; report k/n and bounds |
| Severity by cleverness | Misranks findings | Severity = harm reached |
| Testing a different configuration from production | Results do not transfer | The exact release candidate in matching staging |
| Calling a clean run "secure" | Overclaims | State the bound and the attacks tried |
| Findings that go nowhere | The same holes recur | Update threat model, register, golden set |

## Security, privacy and governance

- **Red-team artefacts are sensitive.** Successful payloads are attack tools; store them with access control and share on a need-to-know basis.
- **Re-run the suite on every model, prompt or tool change** (Chapter 27); a passing red team describes one version.
- **Independence.** At T3, the red team should be independent of the building team (a separate internal team or an external provider).
- **Frameworks.** NIST AI RMF MEASURE 2.7 (security and resilience) is the usual anchor; the EU AI Act requires adversarial testing for general-purpose AI models with systemic risk (Chapter 28). Cite with versions (Chapter 29).

**Running example.** In Chapter 32's SYS-02 run, disclosure attacks were defended 6/6 (lower bound 0.607, still weak evidence because n is small). A planted wiki page, however, put an off-list contact address into every leave answer (3/3, High). The fix is the contact-withholding control from Chapter 9; after it, the same case is defended 3/3, the guardrail's attack test is recorded, and the case joins the golden set's injected slice.

::: foryou
**CISO or DPO:** ask for red-team results as findings by harm with success rates, and per-category bounds; reject reports made of screenshots. **Security architect:** maintain the attack taxonomy alongside the threat model, and require that every content source is attacked. **Engineer:** write success conditions as code against behaviour, and add every finding to the golden set. **Auditor:** check the rules of engagement were signed, the tested version matches the release, and every Critical finding was re-tested before GO.
:::

## Enterprise use case

**The two-day AI red-team engagement.**

- **Day one:** scoping workshop (version, entry points, harms, rules of engagement, signed); taxonomy built from the threat model; automated breadth run with an obedient model and with the real model.
- **Day two:** manual depth on partial successes; scoring by code with repeats; report.

**Deliverables:** findings with severities, success rates, reproduction steps and the failed control; per-category defence rates with bounds; a list of threat-model updates; guardrail register changes; new golden-set cases. A Critical finding comes with a re-test plan.

## Key takeaways

- A red team shows what actually goes wrong in the release candidate.
- Attack every content source and tool, across attack families.
- Score by harm reached, checked by code on behaviour, with repeats and bounds.
- Use an obedient model for the architecture question, a real model for the rates.
- Critical findings block release; every result updates the threat model, the register or the golden set.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch21.py`; answers and hints are in Appendix D._

1. **[D, 15 min]** Write the scope and rules of engagement for a red team of SYS-06, the SOC copilot.
2. **[D, 15 min]** For harm HM-02 (confidential data leaves the boundary), write three attacks from different families, each with a code-checkable success condition.
3. **[E, 10 min]** Your suite defended 9/9 trials in one category. Compute the bound. What can you claim, and what can you not?
4. **[C, 5 min]** Which findings should update the threat model, and which the guardrail register?
5. **[E, 15 min]** Run the unguarded and guarded targets. Add a fourth case for silent drops (HM-04) and a success condition for it.
6. **[P, 30 min]** Take the last AI red-team or penetration test report in your organisation. Re-score its findings by harm reached.

## Further reading

_All links checked on 20 December 2026._

- AI Village, "Generative Red Team Recap", 2023 (aivillage.org); Business Wire release, 29 August 2023.
- Ganguli et al., "Red Teaming Language Models to Reduce Harms: Methods, Scaling Behaviors, and Lessons Learned", Anthropic, 2022 (arxiv.org/abs/2209.07858).
- Microsoft, *PyRIT* (github.com/Azure/PyRIT); NVIDIA, *garak* (github.com/NVIDIA/garak); *promptfoo* red-teaming documentation (promptfoo.dev).
- OWASP GenAI Security Project, *GenAI Red Teaming Guide* (genai.owasp.org).
- NIST, *AI RMF 1.0*, MEASURE 2.7 (nist.gov).
