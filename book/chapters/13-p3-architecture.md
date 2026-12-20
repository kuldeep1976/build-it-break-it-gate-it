# Phase 3: Architecture and Identity

**Learning objective.** Produce architecture decision records (ADRs) and identity records that code can check for existence, completeness, independent approval and agreement with what ships. By the end of the chapter you should be able to run a one-hour architecture and identity review of any AI system and produce findings that an engineer can fix the same day: scope laundering, over- and under-granted agents, identities that are not platform-issued, and toolsets that break the Rule of Two.

**Before you start.** Read Chapters 6, 7 and 8. You need the ideas of scopes, grants and the Rule of Two. Everything runs offline.

**What you will build.** An architecture check that reads a plan (tools, agents, grants, identity issuers) and reports four kinds of finding, plus an ADR template with mandatory criteria. You will catch a write tool hiding behind a `:read` scope, an over-grant and an under-grant, a repository file pretending to be an identity, and an agent that combines untrusted input, sensitive data and email, and then split it so the check passes.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 30 minutes hands-on · **Prerequisites:** Chapters 6–8.

1. What P3 checks, and what people still judge
2. Architecture decision records: categories by tier, mandatory criteria, exit plans
3. The trust-boundary diagram
4. Identity rules: scope laundering, least privilege both ways, platform identity
5. The Rule of Two, computed from tools
6. MCP admission
7. Capabilities of record only rise; what P3 approves, P8 pins
8. Hands-on: four findings and a split
:::

::: keyterms
- **ADR**: architecture decision record: the context, options, criteria, decision and consequences of one design choice.
- **Exit plan**: how you would replace a component (provider, platform), with steps and a tested time to switch.
- **Trust boundary**: a line on the diagram where data or control passes between parties with different trust.
- **Scope laundering**: a tool that writes or acts externally but sits behind a scope named `:read`.
- **Over-grant / under-grant**: grants broader or narrower than the scopes the agent's tools need.
- **Platform-issued identity**: an identity minted by the platform (cloud workload identity, SPIFFE, Vault), not a file in a repository.
- **MCP admission**: the recorded decision to allow an agent to use an MCP server, with evidence.
- **Capability of record**: the set of actions the system is recorded as able to take; it may only grow through re-review.
:::

::: realworld
**A test account, a default password, 64 million records.** In early July 2025, security researchers Ian Carroll and Sam Curry reported what they had found in McHire, the job-application chatbot used by McDonald's franchisees and run by the vendor Paradox.ai. By guessing the password "123456" they got into a McDonald's account on the platform, a test account that, Paradox later said, "had not been logged into since 2019 and frankly, should have been decommissioned". From there, the researchers reported, a flaw in an internal interface exposed records for 64 million applicants, including names, email addresses, phone numbers and chat interactions. Paradox said the researchers viewed and downloaded only five chats containing candidate information, that no data was leaked or made public, and that its other client instances were not affected.

None of this involved the AI model. It was architecture and identity: a test identity that was never retired, an interface that did not check whose data it served, and no review that would have flagged either. AI systems inherit every classic weakness of the platform they run on.

*Sources: Krebs on Security, "Poor Passwords Tattle on AI Hiring Bot Maker Paradox.ai", 17 July 2025; reporting by Wired and others, July 2025. Checked 20 December 2026.*
:::

## Why this matters

Architecture reviews usually check that a diagram exists and that a meeting happened. The failures that matter are in the details:

- a write tool behind a `:read` scope, so approvers think they granted read access;
- agents sharing one service credential, so nothing is attributable and one leak compromises all;
- grants broader than the tools need ("just in case"), or narrower (so what is approved cannot actually run);
- a third-party MCP server admitted because "it's the official one";
- a stale test identity that nobody owns.

P3 turns these into checks. The principle, as in Chapter 3, is a division of labour: **code checks that a design decision exists, is complete, was independently approved and is the one that shipped; people judge whether it was right.**

## Core concepts

### Architecture decision records

An ADR captures one design decision. P3 requires ADRs in specific categories, by tier:

| Tier | Required ADR categories |
|---|---|
| T1 | Model provider; hosting and data residency |
| T2 | + Orchestration (agent framework); tool integration; identity and credentials |
| T3 | + Human oversight design |

Each ADR must contain:

- **at least two options** (including "do nothing" or "build in-house" where real);
- **four mandatory criteria** scored for each option: **security**, **cost**, **data residency**, **exit**;
- the decision and its consequences;
- an **exit plan**: the replacement, the migration steps, the data export format and a tested time to switch;
- approval by a **named person who is not the owner**.

The check verifies structure (two options, four criteria, an exit plan, an independent approver). It cannot tell whether the exit plan is good: a credible one names the replacement and has been rehearsed at least once.

### The trust-boundary diagram

Every P3 package includes one diagram showing components, data stores, identities and **trust boundaries**: where data or control crosses between parties with different trust.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \draw[navy,dashed,rounded corners=4pt] (-1.4,-2.2) rectangle (6.4,1.6);
  \node[font=\sffamily\tiny\bfseries,text=navy,anchor=north west] at (-1.35,1.55) {Your cloud account};
  \draw[amber,dashed,rounded corners=4pt] (7.0,-2.2) rectangle (11.2,1.6);
  \node[font=\sffamily\tiny\bfseries,text=amber!80!black,anchor=north west] at (7.05,1.55) {Third parties};
  \node[dk] (ag) at (0,0) {Triage agent\\\tiny identity: triage-01 (IRSA)};
  \node[bx] (brk) at (2.6,0.9) {Broker};
  \node[ok] (reg) at (2.6,-0.9) {Asset register\\\tiny confidential};
  \node[bx] (gw) at (5.0,0) {Model gateway\\\tiny allow-list, tripwire};
  \node[hl] (llm) at (8.9,0.6) {Model provider\\\tiny region, retention};
  \node[hl] (feed) at (8.9,-1.0) {CVE feed\\\tiny untrusted text};
  \draw[ar] (ag) -- (brk); \draw[ar] (ag) -- (reg); \draw[ar] (ag) -- (gw);
  \draw[ar] (gw) -- node[lb]{TB-1} (llm);
  \draw[ar] (feed.south) |- node[lb,pos=0.75]{TB-2} (0,-1.85) -- (ag.south);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: a trust-boundary diagram for SYS-01A. Inside the organisation's cloud account sit the triage agent, with its own platform-issued identity triage-01, the broker, the confidential asset register and a model gateway that applies the allow-list and tripwire. Outside, in a third-party zone, are the model provider (with region and retention terms) and the CVE feed (untrusted text). Two trust boundaries are labelled: TB-1, from the gateway to the model provider, and TB-2, from the CVE feed into the agent.
:::

Each boundary crossing gets a line in the threat model (Chapter 20): what crosses, in which direction, and which control applies.

### Identity rules

| Rule | Check | Why |
|---|---|---|
| **AR2 Scope laundering** | No write or external tool sits behind a scope ending `:read` | Approvers grant by scope name |
| **AR4 Least privilege, both ways** | Each agent's grants equal exactly the scopes its tools need | Over-grant is unneeded power; under-grant means what was approved cannot run |
| **AR3 Platform-issued identity** | One workload identity per agent from an approved issuer (IRSA, SPIFFE, cloud workload identity, Vault) | A YAML file of grants in a repository is not an identity |
| **Call-scoped writes** | Write credentials minted per call at T2, for every call at T3 | Chapter 7 |
| **AR7 Rule of Two, computed** | No agent holds untrusted-input, sensitive-data and external-action tools together | Computed from the tools, not declared |

Two of these deserve a closer look.

**Scope laundering** happens innocently: a tool starts as `get_ticket`, gains an "update status" feature, and keeps its `ticket:read` scope. Every approval since was made on the belief that the agent could only read. The check is mechanical: tool kind versus scope suffix.

**The Rule of Two is computed, not declared.** Teams describe their agents optimistically ("it only reads"). The check looks at each agent's actual tools: is any marked `untrusted` (reads attacker-writable text), any `sensitive` (reads confidential data), and any `external` (sends or acts outside)? All three in one agent is a finding, whatever the description says.

### MCP admission

For each MCP server an agent may use, P3 records an admission:

- the server's owner, version and pinned `tools/list` digest (Chapter 8);
- the scopes it requires, mapped to agent grants;
- results of the six acceptance attacks;
- the answers to two critical questions: **are unknown arguments rejected or ignored?** and **is authorisation re-checked where the tool runs?**

Admission evidence is only as strong as its weakest test. A server whose vendor "believes" unknown arguments are rejected has not passed.

### Capabilities only rise; P8 pins what P3 approved

- **Capabilities of record only rise.** If P3 reveals a tool or MCP server that the P1 intake never declared, the intake was understated: P1 reopens and the tier is recomputed (Chapter 11).
- **What P3 approves is what P8 pins.** The grants digest and tool-list digests recorded in P3 must equal those in the release profile (Chapter 22). A change after approval is a change to the release.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx] (p1) at (0,0) {P1 intake\\\tiny capabilities declared};
  \node[bx] (p3) at (3.4,0) {P3 records\\\tiny ADRs, grants, admissions};
  \node[bx] (p8) at (6.8,0) {P8 release profile\\\tiny digests pinned};
  \node[dk] (rt) at (10.2,0) {Running system};
  \draw[ar] (p1) -- (p3); \draw[ar] (p3) -- node[lb]{digests must match} (p8); \draw[ar] (p8) -- node[lb]{deploy checks} (rt);
  \draw[dar] (p3.south) to[bend left=25] node[lb,below=2pt]{new capability found: reopen P1} (p1.south);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: how P3 links to the phases around it. The P1 intake declares capabilities; P3 records ADRs, grants and MCP admissions; the P8 release profile pins their digests, which must match P3's; deployment checks the running system against the profile. A dashed arrow from P3 back to P1 shows that a capability discovered in P3 reopens the intake.
:::

::: tryit
Find a tool in a system you know whose name or scope understates what it does: a "get" that also updates, a "read" that also exports. What would an approver have believed when they granted it?
:::

## Practical demonstration

### Step 1: Scope laundering and identity

```python
from solutions import ch13
ch13.q1_laundering()
# ['AR2 scope laundering: update_ticket is write behind ticket:read']
ch13.q5_identity()
# ["AR3 a: identity 'repo_yaml' is not platform-issued"]
```

### Step 2: Least privilege, both ways

```python
ch13.q3_grants()
# {'over':  ["AR4 a: grants ['crm:read', 'crm:write'] != scopes its tools need ['crm:read']"],
#  'under': ["AR4 a: grants ['web:read'] != scopes its tools need ['crm:read', 'web:read']"]}
```

### Step 3: The Rule of Two, then a split

A sales assistant reads web pages (untrusted), reads the CRM (sensitive) and sends email (external):

```python
ch13.q4_split()
# {'one_agent': ['AR7 sales-agent: Rule of Two broken (untrusted + sensitive + external in one agent)'],
#  'split': []}
```

Split into a `web-reader` (web only) and a `crm-actor` (CRM and email), with only structured fields crossing between them (Chapter 10), the check passes.

### The architecture check, annotated

From `code/aidlc/architecture.py`.

```python
PLATFORM_ISSUERS = {"irsa", "spiffe", "azure_wi", "gcp_wi", "vault"}             # (1)

def check(plan: dict) -> list[str]:
    f = []
    tools = {t["name"]: t for t in plan["tools"]}
    for t in tools.values():
        if t["kind"] != "read" and t["scope"].endswith(":read"):                 # (2)
            f.append(f"AR2 scope laundering: {t['name']} is {t['kind']} behind {t['scope']}")
    for agent in plan["agents"]:
        need = {tools[n]["scope"] for n in agent["tools"]}
        grant = set(agent["grants"])
        if grant != need:                                                        # (3)
            f.append(f"AR4 {agent['id']}: grants {sorted(grant)} != scopes its tools need {sorted(need)}")
        if agent.get("identity_issuer") not in PLATFORM_ISSUERS:                 # (4)
            f.append(f"AR3 {agent['id']}: identity '{agent.get('identity_issuer')}' is not platform-issued")
        ts = [tools[n] for n in agent["tools"]]
        if any(t.get("untrusted") for t in ts) and any(t.get("sensitive") for t in ts) \
                and any(t["kind"] == "external" for t in ts):                    # (5)
            f.append(f"AR7 {agent['id']}: Rule of Two broken (untrusted + sensitive + external in one agent)")
    return f                                                                     # (6)
```

1. Approved identity issuers: each mints short-lived, platform-managed identities. Extend the list with your organisation's issuers.
2. **AR2**: a tool that writes or acts externally must not hide behind a `:read` scope.
3. **AR4**: equality, not subset. Both over-grant and under-grant are findings.
4. **AR3**: an identity must come from an approved issuer, not a file the team maintains.
5. **AR7**: the Rule of Two is computed from each agent's tools.
6. Every finding is returned, so a team sees the whole list at once. In production, the plan is generated from the real IAM or OAuth export, not hand-written.

::: troubleshoot
- **`KeyError` on a tool name**: an agent lists a tool that is not in `plan["tools"]`; the plan is inconsistent, which is itself worth fixing.
- **AR4 fires with grants that look identical**: check for duplicate or misspelled scopes (`crm:read` versus `crm.read`).
- **AR7 never fires on an agent you suspect**: the tool records lack the `untrusted` or `sensitive` flags; populate them from the data inventory (Chapter 14).
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Reviewing the diagram, not the grants | The diagram is not what runs | Generate the plan from the real IAM/OAuth export |
| One service account for several agents | No attribution; one leak, all agents | One platform-issued identity per agent |
| Granting "a bit more" for future features | Over-grant is unneeded power now | Grants equal tools' needs; widen through re-review |
| ADRs with one option | No real decision was made | At least two options, four criteria |
| Exit plans that say "we could switch" | Not credible until rehearsed | Name the replacement, export format and tested time |
| Admitting MCP servers on reputation | Descriptions and behaviour can change | Admission with attack results and pinned digest |
| Leaving pilot and test identities in place | Forgotten identities are open doors (McHire) | Retire by record (Chapter 7) |

## Security, privacy and governance

- **A shared credential across agents is the most common finding in client environments.** One identity per agent is the remediation pattern.
- **Retire test and pilot identities** as part of P3 sign-off; the McHire test account is the cautionary example.
- **Data residency** decided in the hosting ADR must match the provider terms recorded in P2 (Chapter 12).
- **Frameworks.** ISO/IEC 42001 Annex A and NIST AI RMF MAP 4.1 (mapping components, including third-party ones) are natural anchors; cite them with the version (Chapter 29). OWASP ASI03 (identity and privilege abuse) and LLM03 (excessive agency) map to AR2–AR4 and AR7.

**Running example.** SYS-02's first design used one service account (`hcm-svc`) for retrieval and case creation, granted `hr:read`, `hr:write` and `case:create`. The P3 check reports AR3 (the account's grants lived in a repository file) and AR4 (`hr:write` is needed by no tool). The approved design splits it into `hr-reader-01` (read, platform-issued) and `hr-case-01` (create a case, with approval), each with exactly the scopes its tools need.

::: foryou
**CISO or DPO:** ask for the architecture check output, generated from real IAM exports, for every T2+ system; shared identities and over-grants are your highest-value findings. **Security architect:** own the ADR template and the trust-boundary diagram standard; insist on rehearsed exit plans for model providers. **Engineer:** name scopes for what tools *do*, and change the scope when a tool's behaviour changes. **Auditor:** sample an agent, compare its grants with its tools' needs, and check the approver of each ADR is not its owner.
:::

## Enterprise use case

**Architecture and identity review (60 minutes).** Collect four things before the meeting:

1. The trust-boundary diagram.
2. One ADR per required category for the tier.
3. The agent table generated from the real IAM or OAuth export: agent, identity issuer, tools, grants.
4. A live demonstration of each MCP server refusing a token for another resource and an undeclared argument.

Run the architecture check on the agent table at the start of the meeting and spend the time on its findings and on the exit plans. Teams adopting the AIDLC typically leave the first review with one or two shared identities to split and at least one scope to rename.

## Key takeaways

- Code checks that a design decision exists, is complete, was independently approved and is the one that shipped; people judge whether it was right.
- ADRs need at least two options, four criteria (security, cost, residency, exit) and a credible exit plan.
- Identity is platform-issued, one per agent, least privilege both ways.
- No write or external tool behind a `:read` scope; the Rule of Two is computed from tools.
- Capabilities of record only rise; what P3 approves, P8 pins.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch13.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Build a plan with a write tool behind a `:read` scope and run `check`. Then find such a tool in a system you know: what would you rename its scope to?
2. **[D, 20 min]** Write an ADR for "tool integration" with two options, the four criteria and an exit plan. What makes the exit plan credible?
3. **[E, 10 min]** Run an over-grant and an under-grant through the check. Why are both release blockers?
4. **[E, 15 min]** An agent reads web content, reads the CRM and can send email. Run the check, then propose a split into two agents and say what crosses the boundary between them.
5. **[E, 5 min]** Give an agent an identity whose issuer is `repo_yaml`. What does the check say, and what would you replace it with on your platform?
6. **[P, 30 min]** Generate the agent table for one AI system from your real IAM or OAuth export and run the four identity rules by hand or with `check`.

## Further reading

_All links checked on 20 December 2026._

- Krebs on Security, "Poor Passwords Tattle on AI Hiring Bot Maker Paradox.ai", 17 July 2025 (krebsonsecurity.com).
- Michael Nygard, "Documenting Architecture Decisions", 2011, and the ADR community templates (adr.github.io).
- SPIFFE project, *SPIFFE and SPIRE concepts* (spiffe.io).
- NIST, *AI RMF 1.0*, MAP 4 (nist.gov/itl/ai-risk-management-framework).
- OWASP GenAI Security Project, *Top 10 for Agentic Applications*, ASI03 (genai.owasp.org).
