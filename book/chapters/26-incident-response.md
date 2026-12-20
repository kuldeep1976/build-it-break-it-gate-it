# AI Incident Response

**Learning objective.** Respond to an AI incident in the right order: contain, preserve evidence, assess, notify, recover and learn. Use a runbook that refuses to skip steps.

## Why this matters

AI incidents look different (an agent filing tickets at the wrong priority, an assistant disclosing HR records, a poisoned document steering answers), but the response discipline is the same as for any security incident. The difference is speed: an agent can act thousands of times before anyone reads a dashboard.

## Core concepts

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,
  st/.style={draw=navy,fill=navysoft,rounded corners=2pt,minimum width=1.75cm,minimum height=0.95cm,align=center},
  arr/.style={-Stealth,line width=0.9pt,teal}]
  \node[st,draw=amber,fill=ambersoft] (d) {Detect};
  \node[st,right=0.3cm of d] (c) {Contain\\kill switch,\\revoke creds};
  \node[st,right=0.3cm of c] (e) {Preserve\\verify + snapshot\\audit};
  \node[st,right=0.3cm of e] (a) {Assess\\scope, harm};
  \node[st,right=0.3cm of a] (n) {Notify\\counsel's\\clocks};
  \node[st,right=0.3cm of n] (r) {Recover\\via release\\gate};
  \node[st,right=0.3cm of r] (l) {Review\\threat model,\\tests};
  \foreach \x/\y in {d/c,c/e,e/a,a/n,n/r,r/l}{\draw[arr] (\x) -- (\y);}
\end{tikzpicture}
\end{center}
```

**Containment first.**

- Trip the kill switch.
- Revoke the agent's credentials and grants (call-scoped credentials make this fast; Chapter 7).
- Drop the system to manual mode.

Containment is automatic where monitors detect a breach (Chapter 24) and one command where a human does.

**Preserve evidence before changing anything.** Verify the audit hash chain and snapshot it with its digest. Snapshot traces, the release profile, grants, prompts and the data stores involved. Changing configuration before you snapshot destroys the evidence.

**Assess.** Which runs, users, records and actions were affected? The completeness invariant and the system-of-record join (Chapter 24) give the denominator. Classify severity by harm reached.

**Notify on counsel's clocks.** Regulatory deadlines differ by regime and by incident type: personal-data breaches under GDPR or India's DPDP, cyber-incident reporting such as CERT-In, and serious-incident reporting for high-risk AI systems under the EU AI Act. Keep them as configuration owned by counsel. The runbook starts the clocks at detection and reports what is overdue.

**Recover through the gates.** The fix is a release like any other (Chapter 22). Mode is restored by a human with runbook exit evidence.

**Review.** Update the threat model, add the attack to the red-team suite, and add a test that keeps the residual visible.

## Practical demonstration

```python
inc.advance("assessed", t)                        # RuntimeError: steps are not skipped
inc.advance("contained", t, kill_switch=True, credentials_revoked=True, mode="recommend_only")
                                                  # RuntimeError: containment means manual mode
inc.advance("evidence_preserved", t, **preserve(audit.entries))
inc.overdue(now)                                  # ['internal']
```

## Security, privacy and governance

- Practise: run a tabletop exercise per AI system each year, using one red-team finding as the scenario.
- Who can trip the kill switch must be decided in advance and appear in the RACI (Chapter 30).

**Running example.** SYS-02 incident: an employee reports seeing a colleague's leave balance.

- *Contain:* switch the assistant to manual mode and revoke its database role.
- *Preserve:* snapshot the audit chain, the answer cache and the index.
- *Assess:* run the residual and permission checks over a week of traces to find every cross-user answer.
- *Notify:* counsel decides on notification to the people and the authority.
- *Recover:* the fixed release comes with an added C-62 attack test.

## Enterprise use case

Add an "AI annex" to the existing incident-response plan: kill-switch owners, credential revocation steps per agent, evidence locations, and a counsel-approved deadline table.

## Key takeaways

- Contain, then preserve, then assess. Never change before you snapshot.
- Deadlines are counsel's configuration; the runbook keeps the clocks.
- Every incident ends with a new test.

## Practical questions

1. Write the containment steps for SYS-01A. How long would each take today?
2. Which evidence would you snapshot for a poisoned-document incident in SYS-02?
3. Who in your organisation owns the notification decision for an AI data leak?
4. Design a tabletop scenario from one red-team finding.
