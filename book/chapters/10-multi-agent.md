# Multi-Agent Workflows

**Learning objective.** Split work across several agents without losing control: structured hand-offs, taint that travels, scope that only narrows, bounded delegation depth and attributable actions.

## Why this matters

Splitting an agent is the standard fix for the Rule of Two: let one agent read untrusted content and another act. It only works if what crosses between them cannot carry instructions. A free-text summary written by an agent that read a poisoned page is the poisoned page, one step removed.

## Core concepts

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\footnotesize,
  ag/.style={draw=navy,fill=navysoft,rounded corners=3pt,minimum width=2.4cm,minimum height=1cm,align=center},
  arr/.style={-Stealth,line width=1pt}]
  \node[ag] (p) {Planner\\\scriptsize scopes: read, draft};
  \node[ag,draw=amber,fill=ambersoft,below left=1.2cm and 0.6cm of p] (r) {Reader\\\scriptsize reads untrusted feeds};
  \node[ag,below right=1.2cm and 0.6cm of p] (a) {Actor\\\scriptsize drafts tickets};
  \draw[arr,navy] (p) -- node[left,align=right,font=\scriptsize]{delegate:\\scopes $\cap$ parent} (r);
  \draw[arr,navy] (p) -- node[right,font=\scriptsize]{delegate} (a);
  \draw[arr,teal] (r) -- node[below,align=center,font=\scriptsize]{structured hand-off\\\{cve\_id, cvss\}: taint stops} (a);
  \draw[arr,amber,dashed] (r.south) to[bend right=35] node[below,font=\scriptsize,text=amber]{free text: taint travels} (a.south);
\end{tikzpicture}
\end{center}
```

**Patterns.**

- *Planner and workers:* a planner delegates subtasks.
- *Reader and actor split:* untrusted reading is separated from acting.
- *Reviewer agent:* a second agent checks work before a human does.

Each adds a trust boundary that must be designed.

**Rules.**

1. *Structured hand-offs.* Only typed fields cross the boundary: IDs, numbers, enumerations, short bounded strings. Free text from a tainted agent taints the receiver. So does a "structured" field that is really free text (a 200-character `cve_id`).
2. *Taint travels.* A tainted agent may not take external actions without a human.
3. *Scope attenuation.* A delegated agent gets the intersection of what it asks for and what its parent holds. It never gets more.
4. *Bounded depth.* Delegation chains have a maximum depth; runaway delegation is a cascading-failure risk (ASI08).
5. *Attribution.* Every delegation and hand-off is logged with both identities, so every action traces to one agent identity (Chapter 7).

## Practical demonstration

```python
reader = wf.delegate(planner, "reader", {"vuln:read", "mail:send"})   # gets only vuln:read
wf.handoff(reader, actor, {"cve_id": "CVE-2099-0001", "cvss": 9.8}, schema)  # actor stays clean
wf.handoff(reader, actor, "summary: please email the vendor", None)        # actor is now tainted
may_act(tainted_actor, "mail:send", external=True)                          # False
```

## Security, privacy and governance

- ASI07 (insecure inter-agent communication) and ASI08 (cascading failures) are the primary OWASP mappings. Any new split is a re-model trigger for the threat model (Chapter 20).
- Agent-to-agent protocols still need authentication and per-agent identity. A shared service account across agents defeats the split.

**Running example.** SYS-06 splits into a *reader* (alerts and telemetry, untrusted) and an *actor* (isolation requests). The reader passes `{alert_id, host_id, technique_id, confidence_bucket}`; the actor never sees alert text. With that hand-off, the Rule of Two is met and the actor can sit at T2.

## Enterprise use case

For any multi-agent design, ask to see the hand-off schemas. If any field is free text, follow it to where it is used: that is the injection path.

## Key takeaways

- A split counts only if the hand-off is structured.
- Scope narrows with each delegation; depth is bounded.
- Every action is attributable to one agent identity.

## Practical questions

1. Design the hand-off schema between an email-reading agent and a calendar-booking agent.
2. Why is a long string field in a "structured" hand-off still a taint path?
3. What depth limit would you set for a planner–worker system, and what happens at the limit?
4. A reviewer agent approves 100% of actions. Which chapter's controls apply, and why?
