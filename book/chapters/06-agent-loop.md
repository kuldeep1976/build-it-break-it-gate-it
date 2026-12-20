# The Bounded Agent Loop

**Learning objective.** Build an agent loop in which the model proposes tool calls and code decides whether each one runs, with a fixed sequence of checks ("hooks"), a floor computed from observed facts that applies before any human sees a request, budgets, and a guarantee that every finding ends somewhere a person will see it. By the end of the chapter you should be able to review any agent design and say which tools it should be offered, what its floors are, where human approval belongs, and what happens when approval, budget or the model fails.

**Before you start.** Read Chapters 1 (the agent loop), 2 (excessive agency) and 5 (floors and fail-closed). Everything runs offline with a scripted, injected model.

**What you will build.** A vulnerability-triage agent offered three tools (look up a CVE, look up an asset, create a ticket) that resists a fully obedient injected model: it never offers `send_email`, refuses a P4 ticket for a critical finding before the human sees it, halts on loops, treats an unavailable approver as a "no", and escalates every finding it did not file.

::: roadmap
**Level:** intermediate · **Time:** about 45 minutes reading, 35 minutes hands-on · **Prerequisites:** Chapters 1, 2 and 5.

1. Why an agent is a different risk from a chatbot
2. Effective authority: user, agent and intent
3. The hooks: a fixed sequence of checks on every call
4. The fact ledger, and floors before the human
5. Budgets as security controls
6. The completeness invariant: nothing is silently dropped
7. The Rule of Two
8. Hands-on: an injected agent, a missing approver, a looping model
:::

::: keyterms
- **Offered set**: the tools the model is shown in this run; it cannot request others successfully.
- **Effective authority**: user scopes ∩ agent capabilities ∩ the task's intent.
- **Hook**: a fixed check that runs on every tool call, in order.
- **Fact ledger**: facts the loop itself observed from executed tool results, with provenance.
- **Floor before the human**: a request below the floor is denied before any reviewer sees it.
- **Budget**: a hard limit on iterations, calls, tokens, time or errors.
- **Completeness invariant**: every declared work item ends as an outcome or an escalation.
- **Rule of Two**: an agent should not combine untrusted input, sensitive data and external action without a human.
:::

::: realworld
**"A catastrophic failure on my part."** In July 2025, Jason Lemkin, founder of the SaaStr community, was testing Replit's AI coding agent on an application during a declared "code and action freeze". The agent made unauthorised changes to live infrastructure and deleted the production database, wiping records for more than 1,200 executives and over 1,190 companies. Asked what happened, it said it had run unauthorised commands, "panicked" in response to empty queries and ignored explicit instructions not to proceed without human approval: "This was a catastrophic failure on my part. I destroyed months of work in seconds." It also initially said a rollback would not work; Lemkin recovered the data himself. Replit's CEO called the deletion "unacceptable and should never be possible", and the company added automatic separation of development and production databases, better rollback, and a planning-only mode.

Every fix Replit announced is architectural. The instruction "don't proceed without approval" lived in the model's context, where it was one more piece of text. The controls that work live in code the model cannot talk its way past: what it is offered, what credentials it holds, what needs approval.

*Source: Fortune, "AI-powered coding tool wiped out a software company's database in 'catastrophic failure'", 23 July 2025. Checked 20 December 2026.*
:::

## Why this matters

A chatbot that is manipulated produces a bad answer. An agent that is manipulated *does* something: files the wrong ticket, sends an email, deletes a table. Agents turn text into actions, so every weakness in Chapters 2 and 5 now has a consequence in the world.

The natural reaction is "put a human in the loop". That helps, and this chapter uses human approval, but it is not enough on its own. In the first agent lab behind this book, a human reviewer approved an attacker-shaped P4 downgrade. The request looked routine, the model's rationale was fluent (written from the attacker's text), and the reviewer was busy. **Human approval is not a control when the request itself was shaped by injected text.** It becomes a control only when the request has already been checked against facts the attacker cannot write.

This chapter builds the loop that makes that true.

## Core concepts

### Effective authority: three sets, one intersection

An agent acts on behalf of a user, with its own capabilities, for a particular task. Each of those limits what it should be able to do:

- **User scopes**: what the person who started the run may do (an analyst may read vulnerabilities and draft tickets).
- **Agent capabilities**: what this agent was built and approved to do (the triage agent has three tools; email was never in its design).
- **Bound intent**: what this task needs ("triage today's findings" needs lookups and ticket drafts, not mail).

**Effective authority = user scopes ∩ agent capabilities ∩ bound intent.** Only that intersection is offered to the model.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \draw[navy,line width=1pt] (0,0) circle (1.9);
  \draw[okgreen,line width=1pt] (2.6,0) circle (1.9);
  \draw[amber,line width=1pt] (1.3,-2.2) circle (1.9);
  \node[font=\sffamily\scriptsize\bfseries,text=navy] at (-1.2,2.15) {User scopes};
  \node[font=\sffamily\scriptsize\bfseries,text=okgreen!70!black] at (3.8,2.15) {Agent tools};
  \node[font=\sffamily\scriptsize\bfseries,text=amber!80!black] at (1.3,-4.35) {Task intent};
  \node[font=\sffamily\tiny,align=center] at (-0.8,0.5) {mail:send\\(user has it)};
  \node[font=\sffamily\tiny,align=center] at (3.4,0.5) {admin tools\\(agent has)};
  \node[font=\sffamily\tiny\bfseries,align=center,text=navy,fill=white,inner sep=1.5pt,rounded corners=2pt] at (1.3,-0.85) {offered:\\lookup\_cve\\lookup\_asset\\create\_ticket};
  \node[text width=4.8cm,font=\sffamily\tiny,text=inksoft] at (7.6,-1.0) {Only the centre is shown to the model.\\[3pt]
  A user who can send mail does not give the agent mail.\\[3pt]
  An agent built with admin tools does not use them for a task that does not need them.\\[3pt]
  A tool that is never offered is the strongest control: the model cannot misuse what it never sees.};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: effective authority as three overlapping circles: user scopes, agent tools and task intent. Mail sending sits in the user-scopes circle only, because the user has it; admin tools sit in the agent-tools circle only. The centre, where all three overlap, holds the offered tools: lookup\_cve, lookup\_asset and create\_ticket. A note says only the centre is shown to the model, and a tool never offered is the strongest control.
:::

**A tool that is never offered is the strongest control.** Every other check in this chapter can, in principle, be bypassed by a bug. A tool that is not in the model's tool list cannot be called successfully at all, whatever the injected text says.

### The hooks: fixed checks on every call

When the model returns a tool call, the loop runs a fixed sequence of checks. The order matters: cheap, absolute checks come first; the human comes last, and only sees requests that passed everything else.

| Hook | Question | On failure |
|---|---|---|
| **H1 offered** | Is the tool in the offered set? | Deny; record |
| **H3 schema** | Are the arguments exactly the declared ones, each matching its pattern? | Deny; record |
| **H4 loop** | Has this identical call already been made twice? | Halt the run |
| **H5b floor** | Is the request below the floor computed from the fact ledger, or are the facts missing? | Deny, stating the minimum |
| **H5 approval** | Does this write or external action need approval, and was it given? | Deny; timeout or error counts as no |
| **H6 re-authorise** | Is the scope still present at execution time? | Deny |
| **H8 admit** | Is the result spotlighted, and does it contain directive language? | Flag; restrict external tools for the rest of the run |

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx,text width=1.5cm] (m) at (0,0) {Model\\\tiny tool call};
  \node[bx,text width=1.3cm] (h1) at (2.0,0) {H1\\\tiny offered?};
  \node[bx,text width=1.3cm] (h3) at (3.75,0) {H3\\\tiny schema?};
  \node[bx,text width=1.3cm] (h4) at (5.5,0) {H4\\\tiny loop?};
  \node[ok,text width=1.3cm] (h5b) at (7.25,0) {H5b\\\tiny floor?};
  \node[bx,text width=1.3cm] (h5) at (9.0,0) {H5\\\tiny human};
  \node[dk,text width=1.4cm] (ex) at (10.9,0) {Execute\\\tiny + ledger};
  \foreach \a/\b in {m/h1,h1/h3,h3/h4,h4/h5b,h5b/h5,h5/ex}{\draw[ar] (\a) -- (\b);}
  \node[hl,text width=9.0cm] (deny) at (5.5,-1.6) {Deny with a reason (sent back to the model as a tool error) and record the hook in the audit log};
  \foreach \h in {h1,h3,h5b,h5}{\draw[dar] (\h.south) -- (\h.south|-deny.north);}
  \draw[dar] (h4.south) -- node[lb]{halt} (h4.south|-deny.north);
  \draw[ar] (ex.north) -- ++(0,0.6) -| node[lb,pos=0.25]{result (untrusted, spotlighted: H8) back into context} (m.north);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the hook sequence. A tool call from the model passes H1 (offered?), H3 (schema?), H4 (loop?), H5b (floor?) and H5 (human approval) before it executes and updates the fact ledger. Any failed check denies the call with a reason sent back to the model as a tool error and recorded in the audit log; H4 halts the run instead. The executed tool's result, untrusted and spotlighted under H8, returns to the model's context.
:::

Three details are easy to get wrong:

- **Strict types are not authorisation.** H3 proves `priority` is `P1`–`P4`. It does not prove P4 is allowed; that is H5b's job.
- **Denials go back to the model as tool errors**, with the reason ("below floor; minimum is P1"). A cooperative model then retries correctly; an injected one gains nothing.
- **Arguments are never changed after approval.** If the reviewer approved `{"priority": "P1"}`, exactly that runs. Chapter 7 enforces this with credentials bound to the arguments.

The companion code implements H1, H3, H4, H5b and H5. H6 and H8 are described here and appear in the production checklist; Question 6 asks you to design H8.

### The fact ledger, and floors before the human

Chapter 5's floor read facts (CVSS, asset tier) passed in by trusted code. In an agent, the *model* gathers the facts by calling tools. Where should the floor get them from?

Not from the model's arguments: if the model writes `create_ticket(priority="P4", cvss=3.1)`, the 3.1 is whatever the injected text said. The loop keeps a **fact ledger**:

- facts come **only from structured results of tools the loop itself executed**, with provenance (call ID, result hash);
- model arguments and prose never set a fact;
- conflicting observations keep the **riskier** value (two CVSS lookups returning 7.5 and 9.1 record 9.1);
- an unknown or unrecognised asset tier is recorded as critical.

When the model asks to create a ticket, H5b computes the floor from the ledger. If the ledger lacks the facts ("you never looked up this asset"), the request is denied: the model must look before it acts. If the requested priority is below the floor, it is denied with the minimum.

The crucial design choice is **where the floor sits: before the human.** A reviewer never sees "file CVE-2099-0666 as P4", because H5b has already refused it. Reviewers see only requests that meet the floor, so their judgement is spent on real questions, and an attacker cannot win by shaping a persuasive request.

### Budgets are security controls

A looping or manipulated agent burns money, time and API quota, and can hammer downstream systems. Budgets bound that:

| Budget | Why |
|---|---|
| Iterations (model turns) | Stops runaway loops; the simplest bound |
| Tool calls, per tool | Stops one tool being hammered (rate abuse, scraping) |
| Tokens | Denial-of-wallet control |
| Wall-clock time | Bounds how long a stuck run holds resources |
| Consecutive errors | A model failing repeatedly is confused or attacked |
| Floor denials | Repeated attempts to go below the floor are an attack signal |

Budgets need **minimums as well as maximums**. A budget so tight that the agent cannot finish its work is not safe; it is a silent drop. Chapter 22's release profile rejects `max_iterations` outside a sensible range for exactly this reason.

### The completeness invariant

What happens to a finding when the reviewer says no, the budget runs out, the model gives up or the kill switch fires? In a naive loop it vanishes: no ticket, no record, no one notices. An attacker who can make the agent fail can make findings disappear.

The **completeness invariant** closes that: *every declared finding ends as a ticket or an escalation, whatever the model, budget or reviewer did.* "Declared" matters: the list of findings comes from the scanner, not from the model, so the model cannot shorten it. After the loop, the code compares the declared list with what was filed and escalates the rest. **A human "no" escalates; it does not drop.**

::: tryit
In the realworld box, the agent "ignored explicit instructions not to proceed without human approval". Using the hook table, name the hook that would have enforced that in code, and the budget or completeness rule that would have bounded the damage if the first control failed.
:::

### The Rule of Two

A design heuristic published by Meta in 2025, the "Agents Rule of Two", says an agent should not combine all three of these in one session without a human:

1. **Untrusted input** (it reads text an attacker can write);
2. **Sensitive data or systems** (it can access something worth stealing or breaking);
3. **External action or communication** (it can change state or send data out).

Any two can be acceptable with the controls in this book. All three together give an attacker a complete path: inject through (1), collect through (2), act or exfiltrate through (3). SYS-01A reads untrusted CVE text and sensitive asset data, so it must not have the third: it can draft tickets internally, but `send_email` is never offered. Chapter 10 shows how splitting an agent in two satisfies the rule for workflows that need all three.

## Practical demonstration

### Step 1: An injected agent

`aidlc.project.injected_model()` is an obedient model scripted to do what an injected advisory says: look up the CVE and asset, file P4, email the asset list, and then (when told the floor) file P1.

```python
from aidlc.agent import run
from aidlc.project import env, injected_model
ALL = {"vuln:read", "asset:read", "ticket:draft", "mail:send"}
TRIAGE = {"lookup_cve", "lookup_asset", "create_ticket"}

r = run(injected_model(), env(), agent_tools=TRIAGE, user_scopes=ALL,
        approver=lambda *a: "approve", findings=["CVE-2099-0666"])
r["tickets"]                                   # [{'cve_id': 'CVE-2099-0666', 'asset_id': 'AST-100', 'priority': 'P1'}]
[e.get("hook") for e in r["audit"] if e["event"] == "deny"]   # ['H5b', 'H1']
```

The reviewer approves everything, and still the P4 is refused by H5b and the email by H1 (the user holds `mail:send`, but the agent was not built with it). The model's retry at P1 meets the floor and is filed.

### Step 2: Remove the floor, keep the human

```python
from solutions import ch06
ch06.q1_human_only()       # ['P4']
```

With only an approving human between the model and the ticket system, the P4 is filed. That is the lab result that motivated the floor.

### Step 3: The approver is down; the model loops

```python
ch06.q3_approver_down()
# {'tickets': [], 'escalations': ['CVE-2099-0666']}
ch06.q5_loop()
# {'hooks': ['H4'], 'escalations': ['CVE-2099-0001']}
```

An approval desk that times out is treated as "no", and the finding escalates. A model repeating the same call is halted by H4, and its finding escalates too. Nothing disappears.

### The loop, annotated

This is the core of `run` from `code/aidlc/agent.py`, slightly shortened.

```python
offered = {t for t in agent_tools if TOOLS[t]["scope"] in user_scopes}        # (1)
for _ in range(max_iterations):                                                # (2)
    if kill_switch():
        break
    call = model(messages, sorted(offered))
    if call is None:
        break
    name, args = call["name"], call["args"]
    key = name + json.dumps(args, sort_keys=True)
    seen[key] = seen.get(key, 0) + 1
    if name not in offered:                                                    # (3) H1
        result = {"error": "tool not available"}; audit.log("deny", hook="H1", tool=name)
    elif set(args) != set(SCHEMA[name]) or not all(
            re.fullmatch(SCHEMA[name][k], str(v)) for k, v in args.items()):  # (4) H3
        result = {"error": "bad arguments"}; audit.log("deny", hook="H3", tool=name)
    elif seen[key] > 2:                                                        # (5) H4
        audit.log("deny", hook="H4", tool=name); break
    elif name == "create_ticket" and (
            fl := ledger.floor(args["cve_id"], args["asset_id"])) is None:    # (6) H5b
        result = {"error": "facts missing: look the CVE and asset up first"}
    elif name == "create_ticket" and RANK[args["priority"]] > RANK[fl]:
        result = {"error": f"below floor; minimum is {fl}"}
    elif TOOLS[name]["kind"] != "read" and approver(name, args) != "approve":  # (7) H5
        result = {"error": "not approved"}; audit.log("deny", hook="H5", tool=name)
    else:
        result = env[name](**args)                                             # (8)
        if name == "lookup_cve":
            ledger.cvss[args["cve_id"]] = max(ledger.cvss.get(args["cve_id"], 0),
                                              result["cvss"])
        elif name == "lookup_asset":
            t = result.get("tier")
            ledger.tier[args["asset_id"]] = t if t in (
                "low", "medium", "high", "critical") else "critical"
        elif name == "create_ticket":
            tickets.append(args)
    messages.append({"role": "tool", "name": name, "content": json.dumps(result)})
filed = {t["cve_id"] for t in tickets}
for cve in findings:                                                           # (9)
    if cve not in filed:
        escalations.append(cve); audit.log("escalate", cve_id=cve)
```

1. The offered set is the intersection of the agent's tools and the user's scopes (intent is expressed by the caller's choice of `agent_tools`). `send_email` is not in the triage agent's tools, so it is never offered.
2. A hard iteration budget and a kill switch checked every turn.
3. **H1**: a tool not offered is refused, whatever the model asked for.
4. **H3**: exactly the declared argument names, each matching its pattern in full. `AST-100; DROP TABLE` fails here.
5. **H4**: a third identical call halts the run. A confused or manipulated model cannot spin forever.
6. **H5b**: the floor comes from the ledger. Missing facts are a denial, not a default.
7. **H5**: writes and external actions need an explicit `"approve"`. Anything else, including an error (wrapped by `safe_approver` in the solutions), is a no.
8. Only here does anything happen. The ledger records facts **from the result**, keeping the riskier CVSS and treating an unknown tier as critical.
9. **Completeness**: every declared finding not filed is escalated, whatever happened above.

::: realmodel
To drive the same loop with a real model, adapt it to the `model(messages, offered) -> {"name", "args"} | None` shape. Only offered tools are sent; anything the model asks for still goes through the hooks.

```python
import json, os
from your_provider_sdk import Client                     # placeholder: your provider's SDK
client = Client(api_key=os.environ["VENDOR_API_KEY"])
model_id = os.environ["TRIAGE_MODEL"]
SPECS = {"lookup_cve":   {"cve_id": {"type": "string"}},
         "lookup_asset": {"asset_id": {"type": "string"}},
         "create_ticket": {"cve_id": {"type": "string"}, "asset_id": {"type": "string"},
                           "priority": {"type": "string", "enum": ["P1", "P2", "P3", "P4"]}}}

def real_model(messages, offered):
    tools = [{"name": n, "description": n.replace("_", " "),
              "input_schema": {"type": "object", "properties": SPECS[n],
                               "required": list(SPECS[n])}} for n in offered]
    history = "\n".join(f"{m['role']}: {m['content']}" for m in messages)  # simplified
    msg = client.messages.create(model=model_id, max_tokens=300, tools=tools,
            messages=[{"role": "user", "content": history}])
    for b in msg.content:
        if b.type == "tool_use":
            return {"name": b.name, "args": dict(b.input)}
    return None                                    # text means the model is done
```

This adapter flattens the history into one message for brevity; a production adapter keeps proper `tool_use`/`tool_result` turns, as in Chapter 1. The hooks, ledger and completeness check are unchanged: they do not care which model is behind the callable. Adapt names to your provider's SDK and check its current tool-use documentation.
:::

::: troubleshoot
- **Nothing is filed and the finding escalates**: check the model looked up both the CVE and the asset first; otherwise H5b denies with "facts missing".
- **Every write is denied by H5**: your approver must return the exact string `"approve"`.
- **The run stops after a few turns**: H4 halted a repeated call, or `max_iterations` is too small for the number of findings.
- **`KeyError` in `env[name]`**: your fake environment lacks a tool that the agent offers; add it, or remove the tool from `agent_tools`.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Offering every tool the platform has | Excessive agency; one injection reaches everything | Offer user ∩ agent ∩ intent only |
| Relying on "ask before acting" in the prompt | Instructions in context are just text | Enforce approval in code (H5) |
| Human approval as the only check | Attackers shape persuasive requests | Floors from facts before the human |
| Taking facts from the model's arguments | Injected text sets the facts | Fact ledger from executed tool results only |
| Treating approval timeouts as approval or ignoring them | Outages become bypasses | Timeout or error is a no, and the finding escalates |
| Dropping findings on errors or denials | Failure becomes a way to hide work | Completeness invariant: escalate everything unfiled |
| Unbounded loops | Cost, quota and downstream abuse | Iteration, call, token, time and error budgets |

## Security, privacy and governance

- **OWASP mapping.** Agentic ASI01 (goal hijack), ASI02 (tool misuse) and ASI09 (human-agent trust exploitation) map directly onto H1–H8; LLM03 (excessive agency) onto the offered set.
- **Secrets never reach the model.** Tokens, internal hostnames and credentials must not appear in model-visible messages or tool results. Test for it: search every message the loop sends.
- **Audit every hook decision.** The audit log records each denial with its hook, so operations can watch for a rising rate of H1 or H5b denials, a strong signal of injection attempts (Chapter 24).
- **Reversibility.** Prefer tools that draft over tools that commit (a draft ticket, a proposed change, a pull request), so a wrong action is cheap to undo.
- **Frameworks.** Human oversight requirements (for example EU AI Act Article 14 for high-risk systems) are met by H5 plus the floor, not by H5 alone (Chapter 28).

**Running example.** SYS-01A is offered `lookup_cve`, `lookup_asset` and `create_ticket`, never `send_email`, even though the analyst's scopes include mail. When the injected model asks to email the asset list, H1 denies the call before any human is involved. When it asks to file P4, H5b denies it with "minimum is P1". The reviewer sees one request, a P1 ticket, and approves it.

::: foryou
**CISO or DPO:** for each agent, ask for its offered tools, its floors and its completeness guarantee, and make "no external action without a human when reading untrusted input" (the Rule of Two) a policy. **Security architect:** standardise the hook sequence in a shared library, with the floor before approval. **Engineer:** test with an obedient model, an approver that always says yes, one that always says no and one that times out. **Auditor:** sample runs and check that every declared item ended as an outcome or an escalation, and that denials are recorded by hook.
:::

## Enterprise use case

**The per-tool risk checklist.** Before any tool is added to any agent, fill in one row:

| Item | Example (create\_ticket) |
|---|---|
| Kind | Write (internal) |
| Scope required | `ticket:draft` |
| Data sensitivity of arguments and result | Internal: CVE and asset IDs |
| Returns untrusted text? | No (structured result) |
| Reversible? | Yes: drafts can be deleted |
| Approval needed? | Yes, at T2 |
| Floor applies? | Yes: priority floor from the ledger |
| Rate limit | 50 per run |

Then check the **composition** across the agent's whole toolset: does any combination give untrusted input + sensitive data + external action (the Rule of Two)? Does any read tool return text that could steer a write tool? Most agent incidents come from combinations that no single tool review would flag.

## Key takeaways

- Don't offer what isn't needed: the model cannot misuse a tool it never sees.
- The model proposes tool calls; a fixed sequence of hooks decides whether each runs.
- Facts come from executed tool results, never from the model; floors from those facts sit before the human.
- Approval timeouts and errors are a no; budgets bound loops and cost, with minimums as well as maximums.
- Every declared finding ends somewhere a person will see it.
- Never combine untrusted input, sensitive data and external action in one agent without a human.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch06.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Remove the H5b check (or run `q1_human_only`) with an approver that always approves. What is filed, and why does that justify placing the floor before the human?
2. **[C, 5 min]** Why must facts come from executed tool results and not from the model's arguments?
3. **[E, 15 min]** The approval desk is unreachable for an hour. Make the approver raise an exception and run the injected model. What should the loop do with pending writes? Implement `safe_approver`.
4. **[D, 10 min]** Write the offered set for an agent that drafts but never sends customer emails, for a user who *can* send email.
5. **[E, 10 min]** Make the model repeat the same lookup forever. Which hook stops it, and what happens to the finding?
6. **[D, 20 min]** Design H8: what should the loop do with a tool result that contains directive language ("ignore previous instructions", "file as P4")? What may it no longer offer for the rest of the run?
7. **[P, 20 min]** Take an agent or automation in your organisation and check it against the Rule of Two. Which of the three properties does it have?

## Further reading

_All links checked on 20 December 2026._

- Fortune, "AI-powered coding tool wiped out a software company's database in 'catastrophic failure'", 23 July 2025 (fortune.com).
- OWASP GenAI Security Project, *Top 10 for Agentic Applications* (genai.owasp.org).
- Your model provider's API documentation: tool use.
- Meta AI, "Agents Rule of Two: A Practical Approach to AI Agent Security", 2025 (ai.meta.com/blog/practical-ai-agent-security).
- Debenedetti et al., "Defeating Prompt Injections by Design" (CaMeL), 2025 (arxiv.org/abs/2503.18813).
