# Phase 9: Operations, Monitoring and Escalation

**Learning objective.** Design monitoring for AI systems that cannot be fooled by the system it watches, notices silence as well as noise, is only allowed to make the system do less, and measures whether human reviewers actually catch what they are there to catch. By the end of the chapter you should be able to answer "who finds out tonight, and how?" for every way an AI system can fail.

**Before you start.** Read Chapters 5 (rescues), 6 (completeness) and 18 (bounds). Everything runs offline.

**What you will build.** A daily monitor that takes its denominator from a system of record, alarms on a lost heartbeat, a dead monitor, an unhandled finding and a rate that is too *low*, and lowers the operating mode (full → recommend-only → manual) but never raises it. You will also compute a lower bound on a human reviewer's catch rate from known-answer canaries.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 5, 6 and 18.

1. Why AI systems fail quietly
2. The monitor must not trust the monitored
3. Silence is not health: heartbeats, dead-man's switches, two-sided bands
4. Operating modes, and why automation only degrades
5. Refute fast, establish slowly
6. Human-in-the-loop assurance with canaries
7. The operations plan and escalation ownership
8. Hands-on: five days, one monitor
:::

::: keyterms
- **System of record**: an authoritative source the AI cannot write (scanner output, EDR alert list, HR system).
- **Heartbeat**: a regular signal that the AI is alive and processing.
- **Dead-man's switch**: an external alarm that fires when the monitor itself stops reporting.
- **Two-sided band**: a normal range for a rate; values below or above it alarm.
- **Operating mode**: full (acts), recommend-only (humans act), manual (AI off).
- **Degrade-only automation**: monitors may lower the mode; only people may raise it.
- **Canary**: a known-answer item planted to test whether a reviewer catches it.
- **Catch rate**: the share of canaries (known-bad items) a reviewer rejects.
:::

::: realworld
**Less than a day on Twitter.** On Wednesday 23 March 2016, Microsoft launched Tay, a chatbot designed to talk with young people on Twitter and learn from its conversations. Within hours, a coordinated group of users exploited it, partly by having it repeat what they said, into posting racist, sexist and otherwise offensive messages. Microsoft took Tay offline within a day. Peter Lee, then head of Microsoft Research, apologised in a blog post: the company had "prepared for many types of abuses of the system" but "had made a critical oversight for this specific attack", and Tay would return only when Microsoft could "better anticipate malicious intent".

The failure itself was a design gap. The operational lesson is about time: the system was causing public harm for hours before people noticed and a human pulled the plug. Monitoring for AI systems has to detect behaviour outside its normal range and lower the system's autonomy automatically, faster than a person reading social media.

*Sources: TechCrunch, "Microsoft apologizes for hijacked chatbot Tay's 'wildly inappropriate' tweets", 25 March 2016; TIME, 25 March 2016. Checked 20 December 2026.*
:::

## Why this matters

Classic monitoring watches for errors, latency and saturation. AI systems add failure modes that produce **no errors at all**:

- **The agent stops working.** In the operations lab behind this chapter, an agent that silently stopped processing left every rate metric in its normal band, because nothing happened: no escalations, no denials, no errors.
- **A control stops firing.** A safety floor that never fires looks exactly like perfect health. Was the floor disabled, or were there no dangerous findings today?
- **The AI's own records are wrong.** If the monitor counts "findings handled" from the agent's audit log, an agent that drops findings also drops them from the count.
- **The reviewer stops reviewing.** A human approver under load approves everything; approval rates look healthy.

Each of these looks like a quiet, successful day. Phase 9's job is to make quiet days prove they are healthy.

## Core concepts

### The monitor must not trust the monitored

**Denominators** ("what should have been handled today") and **breach-deciding facts** (asset tier, detection type) come from a **system of record the AI cannot write**: the scanner's findings list, the EDR's alert list, the HR system. Never from the AI's own audit rows.

The completeness check is then a join: every item in the system of record must appear as handled (a ticket or an escalation). Anything left over is a breach.

### Silence is not health

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[ok] (sor) at (0,1.0) {System of record\\\tiny scanner, EDR};
  \node[bx] (ai) at (0,-0.6) {AI system\\\tiny heartbeat every 5 min};
  \node[dk,text width=2.4cm] (mon) at (3.6,0.2) {Monitor\\\tiny join, bands, invariants};
  \node[hl,text width=2.4cm] (dms) at (7.0,1.2) {Dead-man's switch\\\tiny external, owner, $\leq$60 min};
  \node[bx,text width=2.4cm] (act) at (7.0,-0.4) {Degrade mode\\\tiny full $\rightarrow$ recommend $\rightarrow$ manual};
  \node[bx,text width=2.0cm] (pg) at (10.2,-0.4) {Page owner\\\tiny P1 SLA};
  \draw[ar] (sor) -- node[lb]{denominator} (mon); \draw[ar] (ai) -- node[lb]{handled, rates} (mon);
  \draw[ar] (mon) -- node[lb]{I'm alive} (dms); \draw[ar] (mon) -- (act); \draw[ar] (act) -- (pg);
  \draw[dar] (dms.east) -| (pg.north);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the monitoring design. The system of record provides the denominator and the AI system provides what it handled, its rates and a heartbeat every five minutes. The monitor joins them, checks bands and re-checks invariants. It reports "I'm alive" to an external dead-man's switch with a named owner and a timeout of at most 60 minutes. On a breach, the monitor degrades the mode from full to recommend-only to manual and pages the owner under a P1 SLA; the dead-man's switch pages the owner directly if the monitor goes silent.
:::

Four mechanisms make silence visible:

1. **A heartbeat on the AI.** The AI reports regularly; a missing heartbeat is a breach.
2. **A dead-man's switch on the monitor.** An external service with a named owner expects the monitor to check in (at most every 60 minutes). A dead monitor sees nothing, so a monitor's crash **counts as a breach**, never as health.
3. **Two-sided bands.** A rate **below** its band alarms, just as one above it does. If the escalation rate is normally 2–15% and today it is 0%, something stopped working.
4. **Post-hoc invariant re-checks.** Recompute every floor from system-of-record facts after the fact: did any P1-eligible finding end below P1? A floor that silently stopped applying is found within a day.

Bands need data: run in recommend-only mode for two weeks or more to learn the normal range and its natural variation before a band can be credible.

### Operating modes and degrade-only automation

| Mode | AI does | Humans do |
|---|---|---|
| **full** | Acts within its floors and approvals | Approve writes; handle escalations |
| **recommend\_only** | Recommends | Every action |
| **manual** | Nothing (off) | Everything |

**Automation only degrades.** Allowed automatic breach actions: page someone, lower the mode, requeue items to analysts, raise sampling, demote one detection, open an incident. **Restoring the mode is a human decision**, with runbook exit evidence (what was wrong, what was fixed, what test shows it). A monitor that could raise the mode could be tricked into raising it.

### Refute fast, establish slowly

Trust is asymmetric:

- **One confirmed false closure demotes a detection immediately.** A single counterexample refutes "this detection's closures are safe".
- **Establishing safety needs a lower bound.** To claim a closure precision of at least 0.98 with 95% confidence, you need 149 clean labels in a row (Chapter 18's zero-failure rule).

### Human-in-the-loop assurance

Chapter 6 placed floors before humans so that reviewers see only requests that meet facts. But a human approval is still a control only if you **measure what it catches**:

- **Known-answer canaries**: plant items that should be rejected (a request below a floor that the floor was configured to let through for the test, a clearly wrong ticket) at a low rate in the reviewer's queue.
- **Canaries must look real**: same asset mix, timing and format as real items. A "smart rubber stamp" learns to spot canaries by unusual IDs or patterns and approves everything else.
- **Suspension on a miss**: a missed canary suspends that reviewer's approvals pending review.
- **A lower bound on catch rate**: 20 of 20 canaries caught supports a catch rate above 0.86; 19 of 20 only above 0.78.

Reviewer metrics are personal data about employees: they need a purpose, retention and a transparency notice to reviewers.

### The operations plan and escalation ownership

The P9 operations plan is a release prerequisite (Chapter 22). It names:

- the **escalation owner** and their P1 SLA, per shift;
- the monitors, their data sources and bands;
- the breach actions and who can restore the mode;
- the dead-man's switch owner;
- reviewer assurance (canary rate, suspension rule);
- links to incident runbooks (Chapter 26).

::: tryit
For an AI system you know, list three ways it could fail without producing an error. For each, write which signal would reveal it, and where that signal's data comes from.
:::

## Practical demonstration

### Step 1: Five days, one monitor

```python
from solutions import ch24
ch24.q1_silent_failures()
# {'healthy': 'full', 'floor_stopped_firing': 'recommend_only', 'agent_stopped': 'manual',
#  'monitor_dead': 'manual', 'one_finding_dropped': 'manual'}
```

On the "floor stopped firing" day, every count looks normal except the escalation rate, which fell to zero, below its band. A one-sided monitor would have called it a quiet day.

### Step 2: Automation only lowers

```python
ch24.q3_only_lowers()
# ['manual', 'recommend_only', 'manual']
```

`lower("manual", "full")` stays manual: nothing automatic can raise the mode.

### Step 3: What canaries show

```python
ch24.q4_canary_catch_bound(20, 20)   # 0.861
ch24.q4_canary_catch_bound(19, 20)   # 0.784
```

### The monitor, annotated

From `code/aidlc/ops.py`.

```python
MODES = ("manual", "recommend_only", "full")                                   # (1)

def lower(current: str, target: str) -> str:
    return min(current, target, key=MODES.index)                               # (2)

def evaluate(day: dict, normal_mode: str = "full") -> dict:
    mode, breaches = normal_mode, []
    if day["monitor_last_seen_age_min"] > 15:                                  # (3)
        return {"mode": "manual", "breaches": ["dead-man's switch: the monitor itself is silent"]}
    if day["last_heartbeat_age_min"] > 30:                                     # (4)
        mode, breaches = lower(mode, "manual"), breaches + ["heartbeat lost"]
    unhandled = set(day["findings_in_system_of_record"]) - set(day["handled_ids"])
    if unhandled:                                                              # (5)
        mode = lower(mode, "manual")
        breaches.append(f"completeness: {len(unhandled)} findings never handled")
    n = len(day["findings_in_system_of_record"]) or 1
    rate, (lo, hi) = day["escalations"] / n, day["band"]
    if not lo <= rate <= hi:                                                   # (6)
        mode = lower(mode, "recommend_only")
        breaches.append(f"escalation rate {rate:.3f} outside [{lo}, {hi}]")
    return {"mode": mode, "breaches": breaches}
```

1. Modes are ordered from least to most autonomous.
2. `lower` returns the less autonomous of the two: it can never raise the mode.
3. A silent monitor means manual mode, immediately. In production the dead-man's switch runs outside the monitor, so it fires even if the monitor process is gone.
4. A lost heartbeat means the AI may have stopped.
5. **Completeness from the system of record**: findings the scanner reported that were never handled.
6. **Two-sided band**: too few escalations is as suspicious as too many.

::: troubleshoot
- **The monitor drops to recommend-only every day**: the band was set without baseline data; run recommend-only for two weeks and set the band from the observed range.
- **Completeness breaches on items handled late**: align the join window with the SLA (for example, items from yesterday must be handled by 09:00 today).
- **Reviewers learn the canaries**: check that canaries match real items' distribution, timing and identifiers.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Counting from the AI's own logs | A dropping agent drops its own counts | Denominators from the system of record |
| Upper bands only | A control that stops firing looks healthy | Two-sided bands |
| No watch on the monitor | A dead monitor reports nothing, which looks fine | External dead-man's switch; crash = breach |
| Automation that restores modes | Can be tricked into raising autonomy | Degrade-only; humans restore with evidence |
| Trusting approval rates | Rubber stamps approve everything | Canaries, suspension, catch-rate bounds |
| Going live without an owner | Breaches page nobody | Escalation owner and SLA before release |
| Bands set by guesswork | Constant false alarms, then ignored alarms | Baseline from recommend-only operation |

## Security, privacy and governance

- **Reviewer metrics are employee personal data**: purpose, retention and a transparency notice to reviewers; consult works councils where required.
- **Post-market monitoring.** EU AI Act Article 72 (provider post-market monitoring) and Article 26(5) (deployer monitoring) apply to high-risk systems; check the current text and application dates (Chapter 28).
- **Monitoring data is a P4 store** (Chapter 14) with retention and access control.
- **Frameworks.** NIST AI RMF MANAGE 4.1 (post-deployment monitoring) and ISO/IEC 42001 clause 9.1 (monitoring, measurement, analysis and evaluation).

**Running example.** SYS-06's monitor joins the EDR's alert list (system of record) against the copilot's handled alerts every 15 minutes. One day, the closure floor stopped firing after a configuration change: every rate stayed in band except the escalation rate, which fell below its lower bound and dropped the copilot to recommend-only within the hour. The SOC lead restored full mode the next day with exit evidence: the configuration fix, a passing floor test and a clean post-hoc invariant check of the previous 24 hours.

::: foryou
**CISO or DPO:** ask "who finds out tonight?" for each silent failure mode, and require that monitors can only reduce autonomy. **Security architect:** put the system-of-record join and the dead-man's switch in the reference design for every agent. **Engineer:** set two-sided bands from baseline data, and test the monitor with a stopped agent and a dead monitor. **Auditor:** check that denominators come from a system of record, that mode restorations have exit evidence, and that reviewer canary results exist.
:::

## Enterprise use case

**"Who finds out tonight?" (45 minutes).** For each failure below, ask who is paged, from which data, within what time, and what the system does automatically:

| Failure | Expected answer (example) |
|---|---|
| The AI stops | Heartbeat lost → manual mode → page on-call in 30 minutes |
| The AI floods (acts too much) | Upper band breach → recommend-only → page |
| The floor stops firing | Lower band breach and invariant re-check → recommend-only → page |
| The monitor dies | Dead-man's switch → page monitor owner within 60 minutes |
| The audit log is edited | Chain verification fails → incident (Chapter 26) |
| A reviewer rubber-stamps | Missed canary → reviewer suspended → page SOC lead |

Gaps in this table are the operations backlog.

## Key takeaways

- AI systems fail quietly; quiet days must prove they are healthy.
- Take denominators and breach-deciding facts from a system of record the AI cannot write.
- Alarm on silence and on rates that are too low; a dead monitor is a breach.
- Monitors may only lower the mode; people restore it, with evidence.
- Refute fast, establish slowly.
- A human approval is a control only when canaries show what it catches.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch24.py`; answers and hints are in Appendix D._

1. **[E, 15 min]** List three ways your AI could fail silently. Reproduce them with `q1_silent_failures`. Which monitor catches each?
2. **[D, 10 min]** Set a two-sided band for an escalation rate. What data do you need before the band is credible?
3. **[C, 5 min]** Why must a monitor's crash count as a breach?
4. **[D, 15 min]** Design a canary for a human reviewer of agent actions. What makes a canary detectable by a "smart rubber stamp"?
5. **[E, 5 min]** A reviewer caught 19 of 20 canaries. What catch rate can you claim, and what should happen to the reviewer?
6. **[P, 45 min]** Run "who finds out tonight?" for one AI system in your organisation.

## Further reading

_All links checked on 20 December 2026._

- TechCrunch, "Microsoft apologizes for hijacked chatbot Tay's 'wildly inappropriate' tweets", 25 March 2016 (techcrunch.com).
- Google, *Site Reliability Engineering*, chapter "Monitoring Distributed Systems" (sre.google/books).
- European Union, *Regulation (EU) 2024/1689 (AI Act)*, Articles 26 and 72 (eur-lex.europa.eu).
- NIST, *AI RMF 1.0*, MANAGE 4 (nist.gov/itl/ai-risk-management-framework).
