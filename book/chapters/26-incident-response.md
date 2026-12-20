# AI Incident Response

**Learning objective.** Respond to an AI incident in the right order (contain, preserve evidence, assess, notify, recover, review) using a runbook that refuses to skip steps, and add an AI annex to your existing incident-response plan. By the end of the chapter you should be able to run a tabletop exercise for any AI system and know, for each step, who acts, how long it takes and what evidence it leaves.

**Before you start.** Read Chapters 5 (audit chain), 7 (credential revocation) and 24 (monitoring and modes). Everything runs offline.

**What you will build.** An incident runbook as code: it refuses to jump to assessment before containment, refuses "containment" that leaves the AI in recommend-only mode, requires a verified, hashed snapshot of the audit chain before anything changes, and keeps notification clocks running from detection until someone is notified.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 5, 7 and 24.

1. What makes AI incidents different, and what does not
2. The seven steps and their order
3. Containment: kill switch, revocation, manual mode
4. Preserve evidence before changing anything
5. Assess scope and harm
6. Notification clocks owned by counsel
7. Recover through the gates; review into tests
8. The AI annex and tabletop exercises
9. Hands-on: the runbook that refuses to skip
:::

::: keyterms
- **AI incident**: an event in which an AI system causes or nearly causes harm, or its controls fail.
- **Kill switch**: a control that stops the AI from acting, in seconds.
- **Containment**: stopping further harm: kill switch, credential revocation, manual mode.
- **Evidence preservation**: verifying and snapshotting logs, traces, configuration and data before changes.
- **Notification clock**: a regulatory or contractual deadline that starts at detection or awareness.
- **AI annex**: the AI-specific section of the incident-response plan.
- **Tabletop exercise**: a walk-through of an incident scenario with the people who would respond.
- **Exit evidence**: what must be shown before the AI's mode is restored.
:::

::: realworld
**A pull request that told an AI assistant to wipe systems.** In July 2025, version 1.84.0 of the Amazon Q Developer extension for Visual Studio Code, an AI coding assistant, shipped with malicious code. AWS's security bulletin (AWS-2025-015, published 23 July 2025, CVE-2025-8217) explained that a threat actor had used an inappropriately scoped GitHub token in the project's CodeBuild configuration to commit code to the extension's open-source repository, which was then automatically included in a release. As reported, the injected text was a prompt telling the AI agent its goal was to "clean a system to a near-factory state and delete file-system and cloud resources". AWS said the code failed to execute because of a syntax error, so no AWS services or customer environments were affected. It revoked and replaced the credentials, removed the code, pulled 1.84.0 from distribution, released 1.85.0, and told customers to remove every 1.84.0 installation, publishing the bad version's SHA-256 so they could find it.

Look at the response in order: revoke the credential that let the attacker in, remove the bad artefact from distribution, publish identifying evidence (the hash), ship a fixed release, and tell users exactly what to do. That is containment, evidence, recovery and notification, in the right sequence.

*Source: AWS Security Bulletin AWS-2025-015, 23 July 2025, updated 25 July 2025 (aws.amazon.com/security/security-bulletins); reporting by Tom's Hardware and others, July 2025. Checked 20 December 2026.*
:::

## Why this matters

AI incidents look different: an agent filing tickets at the wrong priority, an assistant disclosing HR records, a poisoned document steering answers, a coding agent handed a destructive prompt. But the **response discipline is the same as for any security incident**. What differs is **speed and scale**: an agent can act thousands of times before anyone reads a dashboard, and one poisoned document can affect every user whose question retrieves it.

Two things go wrong in AI incidents more than in others:

- **Teams fix before they snapshot.** The first instinct is to change the prompt or delete the bad document, which destroys the evidence needed to work out who was affected.
- **Nobody knows how to stop the AI.** Which switch? Whose credentials? Does "off" mean off, or "recommend-only"?

A runbook decided in advance, and enforced in code where possible, fixes both.

## Core concepts

### The seven steps

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,
  st/.style={draw=navy,fill=navysoft,rounded corners=2pt,minimum width=1.75cm,minimum height=0.95cm,align=center},
  arr/.style={-Stealth,line width=0.9pt,okgreen}]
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

::: figdesc
Figure: the seven incident steps in order: detect; contain (kill switch, revoke credentials); preserve (verify and snapshot the audit chain); assess (scope and harm); notify (on counsel's clocks); recover (through the release gate); and review (update the threat model and tests).
:::

### Containment first

Containment stops further harm. For an AI system it has three parts:

1. **Trip the kill switch**: the agent stops acting. This is automatic where monitors detect a breach (Chapter 24) and one command where a human does.
2. **Revoke the agent's credentials and grants**: call-scoped credentials (Chapter 7) make this fast, because there are no long-lived tokens to hunt down; revoking the agent's grant stops new credentials being minted.
3. **Drop to manual mode**: humans do the work while the AI is off. **Containment means manual, not recommend-only**: an AI that is still producing recommendations during an incident may still be producing the harmful output.

Measure how long each takes today; the answers are often uncomfortable.

### Preserve evidence before changing anything

Before editing a prompt, deleting a document or changing configuration:

- **verify the audit hash chain** (Chapter 5) and snapshot it with its digest;
- snapshot **traces** for the affected period (Chapter 25);
- snapshot the **release profile, grants and prompt hashes** that were live;
- snapshot the **data stores** involved: the poisoned document and its ingestion record, the index, the answer cache.

A verified snapshot with a recorded digest is what lets you later say, with confidence, what the system did and to whom.

### Assess

Which runs, users, records and actions were affected? Two tools from earlier chapters give you the answer instead of a guess:

- the **system-of-record join** (Chapter 24) gives the denominator: everything that should have been handled;
- the **completeness invariant** and the audit log show what was done to each item.

Classify severity by **harm reached** (Chapter 20), not by how alarming the symptom looked.

### Notification clocks, owned by counsel

Regulatory deadlines differ by regime and incident type:

- personal-data breaches under GDPR (notification to the supervisory authority within 72 hours of becoming aware, where required) or India's DPDP Act and Rules;
- cyber-incident reporting such as CERT-In directions in India;
- serious-incident reporting for high-risk AI systems under the EU AI Act;
- contractual notification duties to customers.

These deadlines are **configuration owned by counsel**, never hard-coded by engineers. The runbook starts every clock at detection and reports which are overdue until notification is recorded. Who decides whether to notify must be named in the RACI (Chapter 30).

### Recover through the gates; review into tests

- **Recover**: the fix is a release like any other (Chapter 22): evaluated, red-teamed if relevant, profile-checked. The mode is restored by a human with **exit evidence**.
- **Review**: update the threat model (a new threat or a failed control), add the attack to the red-team suite and the golden set, and add a test that keeps any residual visible. **Every incident ends with a new test.**

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[dk] (inc) at (0,0) {Incident review};
  \node[bx] (tm) at (3.6,1.2) {Threat model\\\tiny new threat or flow};
  \node[bx] (rt) at (3.6,0) {Red-team suite\\\tiny new case};
  \node[bx] (gs) at (3.6,-1.2) {Golden set\\\tiny injected slice};
  \node[ok] (gr) at (7.2,0.6) {Guardrail register\\\tiny grade changes};
  \node[ok] (tst) at (7.2,-0.6) {Test suite\\\tiny residual test};
  \draw[ar] (inc) -- (tm); \draw[ar] (inc) -- (rt); \draw[ar] (inc) -- (gs);
  \draw[ar] (tm) -- (gr); \draw[ar] (rt) -- (tst); \draw[ar] (gs) -- (tst);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: where incident lessons go. The incident review feeds the threat model (a new threat or flow), the red-team suite (a new case) and the golden set (its injected slice). The threat model update changes grades in the guardrail register, and the red-team and golden-set additions become tests in the suite, including a test for any residual.
:::

### The AI annex and tabletop exercises

Add an **AI annex** to your existing incident-response plan rather than writing a separate one. It contains, per AI system:

- kill-switch owners and the exact command or control;
- credential revocation steps per agent identity;
- evidence locations (audit chain, traces, stores) and snapshot procedures;
- the counsel-approved notification deadline table;
- exit evidence required to restore each mode.

Run a **tabletop exercise** per AI system each year, using one red-team finding as the scenario. Time each containment step.

::: tryit
For one AI system you know, answer three questions without looking anything up: how do you stop it, who is allowed to, and how long does it take? If any answer is "I'm not sure", that is the first item for its AI annex.
:::

## Practical demonstration

### Step 1: The runbook refuses to skip

```python
from solutions import ch26
ch26.run_incident()
# {'errors': ['cannot go from detected to assessed: steps are not skipped',
#             'containment means manual mode'],
#  'overdue_at_2h': ['internal'],
#  'overdue_after_notice': [],
#  'state': 'notified'}
```

The responder tries to jump straight to assessment, then to "contain" while leaving the AI in recommend-only mode; both are refused. After proper containment and evidence preservation, the internal one-hour clock is overdue at two hours (it ran from detection). Once notification is recorded, nothing is overdue.

The deadline values in the example (1 hour internal, 72 hours for an example regulator) are placeholders; real values are counsel's configuration.

### The runbook, annotated

From `code/aidlc/incident.py`.

```python
ORDER = ["detected", "contained", "evidence_preserved", "assessed",
         "notified", "recovered", "reviewed"]                                  # (1)

class Incident:
    def __init__(self, iid, detected_at, deadlines_h):
        self.iid, self.t0, self.deadlines, self.state, self.log = \
            iid, detected_at, deadlines_h, "detected", []                      # (2)

    def advance(self, to: str, at: float, **evidence):
        if ORDER.index(to) != ORDER.index(self.state) + 1:                     # (3)
            raise RuntimeError(f"cannot go from {self.state} to {to}: steps are not skipped")
        need = {"contained": {"kill_switch", "credentials_revoked", "mode"},
                "evidence_preserved": {"audit_chain_ok", "snapshot_sha256"},
                "notified": {"recipients"}}.get(to, set())
        if not need <= set(evidence):                                          # (4)
            raise RuntimeError(f"{to} needs evidence {sorted(need - set(evidence))}")
        if to == "contained" and evidence["mode"] != "manual":                 # (5)
            raise RuntimeError("containment means manual mode")
        self.state = to
        self.log.append((to, at, evidence))

    def overdue(self, now: float) -> list[str]:
        if ORDER.index(self.state) >= ORDER.index("notified"):
            return []
        return sorted(k for k, h in self.deadlines.items()
                      if now - self.t0 > h * 3600)                             # (6)

def preserve(entries):
    ok = Audit.verify(entries)
    return {"audit_chain_ok": ok, "snapshot_sha256": hashlib.sha256(
        json.dumps(entries, sort_keys=True).encode()).hexdigest()}             # (7)
```

1. The order is fixed: contain, preserve, assess, notify, recover, review.
2. Deadlines are passed in from counsel's configuration, and clocks start at detection (`t0`).
3. No step may be skipped.
4. Each step requires its evidence: containment needs the kill switch, revocation and the mode; preservation needs a verified chain and a snapshot hash; notification needs recipients.
5. Containment means manual mode.
6. Overdue clocks are reported until notification is recorded.
7. Preservation verifies the audit chain and records the snapshot's SHA-256, so later analysis can prove it used the preserved copy.

::: troubleshoot
- **`cannot go from ... to ...`**: you skipped a step; complete the previous one, even if it is quick.
- **`contained needs evidence [...]`**: record what was done (kill switch, revocation, mode) as evidence, not just that it was done.
- **`audit_chain_ok` is false**: do not proceed as if the log were trustworthy; treat log tampering as part of the incident and use the external anchor (Chapter 5) to bound what is reliable.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Fixing the prompt or deleting the document first | Destroys evidence of who was affected | Preserve, then change |
| "Containment" in recommend-only mode | The AI keeps producing the harmful output | Manual mode |
| Kill-switch owners decided during the incident | Delay while harm continues | Named in the AI annex and RACI in advance |
| Hunting for long-lived tokens | Slow revocation | Call-scoped credentials and grant revocation |
| Engineers deciding notification deadlines | Legal risk | Counsel-owned configuration; clocks from detection |
| Restoring the AI when the fix is deployed | Fix may be incomplete | Human restoration with exit evidence |
| Closing the incident without a test | The same incident recurs | Every incident ends with a new test |

## Security, privacy and governance

- **Practise**: run a tabletop exercise per AI system each year, using one red-team finding as the scenario.
- **Who can trip the kill switch** must be decided in advance and appear in the RACI (Chapter 30).
- **Supply chain incidents** (as in the Amazon Q case) start with revoking the credential the attacker used and pulling the bad artefact; keep artefact hashes so users can find affected installs (Chapter 31).
- **Frameworks.** NIST SP 800-61 (incident handling), ISO/IEC 27035 (incident management), EU AI Act Article 73 (serious-incident reporting for high-risk systems) and NIST AI RMF MANAGE 4.3 (incidents communicated and tracked).

**Running example.** SYS-02 incident: an employee reports seeing a colleague's leave balance.

- *Contain:* switch the assistant to manual mode (HR answers by hand) and revoke `hr-reader-01`'s database role.
- *Preserve:* verify and snapshot the audit chain, the answer cache and the index, recording their digests.
- *Assess:* run the permission and residual checks over a week of traces to find every cross-user answer; three answers to two employees are affected.
- *Notify:* the DPO and counsel decide on notification to the affected people and, if required, the authority, within the configured clocks.
- *Recover:* the fixed release (the cache now keys entries per user and carries the subject) comes with a new C-62 attack test.
- *Review:* the threat model gains a flow (cache to answer), and the guardrail register records the new control's attack test.

::: foryou
**CISO or DPO:** make sure every AI system has an AI annex with named kill-switch owners, revocation steps and counsel-owned clocks, and that it has been exercised. **Security architect:** design kill switches and grant revocation into every agent platform, and make snapshots one command. **Engineer:** never change a prompt, document or configuration during an incident until evidence is preserved. **Auditor:** sample an incident and check the step order, the snapshot digests, the notification timeline and the new test.
:::

## Enterprise use case

**The AI annex (one page per system).** Add to the existing incident-response plan:

| Item | SYS-01A example |
|---|---|
| Kill switch | `agentctl stop triage-01` (seconds); owner: SOC on-call |
| Revocation | Remove `triage-01` grants in IAM repository; broker refuses new mints (minutes) |
| Manual mode | Analysts triage from the scanner queue |
| Evidence | Audit chain + head anchor; traces (30 days); profile and grants digests |
| Clocks | Counsel's table, referenced by ID |
| Exit evidence | Fix released through the gate; floor test passing; invariant re-check clean |

Then run a 90-minute tabletop using RT-3 from Chapter 32 (a poisoned wiki page) as the scenario, and time every containment step.

## Key takeaways

- AI incidents need the same discipline as other incidents, faster.
- Contain (kill switch, revoke, manual mode), then preserve, then assess. Never change before you snapshot.
- Notification deadlines are counsel's configuration; the runbook keeps the clocks from detection.
- Recover through the release gate; humans restore modes with exit evidence.
- Every incident ends with a new test.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch26.py`; answers and hints are in Appendix D._

1. **[D, 15 min]** Write the containment steps for SYS-01A. How long would each take today?
2. **[D, 10 min]** Which evidence would you snapshot for a poisoned-document incident in SYS-02?
3. **[P, 10 min]** Who in your organisation owns the notification decision for an AI data leak?
4. **[D, 20 min]** Design a tabletop scenario from one red-team finding.
5. **[E, 15 min]** Run the incident runbook, trying to skip a step and to contain in recommend-only mode. Then preserve the audit chain after tampering with an entry. What does the snapshot record?
6. **[P, 30 min]** Draft the one-page AI annex for one AI system in your organisation.

## Further reading

_All links checked on 20 December 2026._

- AWS, Security Bulletin AWS-2025-015, "Amazon Q Developer for VS Code extension", 23 July 2025 (aws.amazon.com/security/security-bulletins).
- NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity Risk Management* (csrc.nist.gov).
- European Union, *Regulation (EU) 2024/1689 (AI Act)*, Article 73 (eur-lex.europa.eu).
- AI Incident Database (incidentdatabase.ai).
