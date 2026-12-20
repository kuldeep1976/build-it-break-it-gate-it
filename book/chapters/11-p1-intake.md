\part{The Lifecycle, Phase by Phase}

# Phase 1: Intake and Risk Tiering

**Learning objective.** Run an AI use-case intake that an organisation can adopt this quarter: which questions to ask, how to compute a risk tier instead of trusting the declared one, how to check answers against evidence, what the outcomes mean, who does what, and how to start small and mature.

**Before you start.** Read Chapter 1 (context, tools, RAG) and Chapter 3 (tiers and the lifecycle spine). Chapters 6 and 9 help with the capability questions but are not required.

**What you will build.** A completed intake for each of the three running examples, a computed tier for each, and an evidence check that catches an understated intake. Along the way you will produce an intake form you can copy, a scoring rubric, a workflow and a RACI.

## Why this matters

Every later phase depends on the tier. It decides which records are required (Chapter 3), how strict the evaluation thresholds are (Chapter 19), whether a third signer is needed at release (Chapter 22) and how often the system is reviewed (Chapter 27). Get the tier wrong and the whole lifecycle is calibrated to the wrong risk.

Three things go wrong in organisations without a proper intake:

1. **AI arrives unregistered.** Teams switch on an AI feature in a SaaS product, call a model API from a script, or connect an MCP server to an assistant. Nobody records it, so nobody governs it (Chapter 30).
2. **Owners describe intentions, not capabilities.** "It only suggests" is the most common answer, even when the deployed configuration lets it create records, send messages or close alerts. In the synthetic portfolio used to build this chapter, four of six systems understated their tier.
3. **The intake is a document nobody checks.** A form filled once, signed, and never compared with what was deployed is a claim, not evidence.

The goal of Phase 1 is therefore narrow and practical: **register every AI system, compute its tier from evidence, and route it to the right next steps.** It is not a full risk assessment. Phases 2–7 do that, at a depth the tier decides.

## Core concepts

### What counts as an "AI system" for intake

Use a broad, testable definition so nothing slips through:

> Any system or feature in which a machine-learning model, including a third-party model reached through an API or embedded in a product, produces content, recommendations, classifications or actions that the organisation uses.

That includes:

- internally built applications and agents;
- AI features switched on in existing SaaS products (copilots in productivity suites, CRM assistants, ticket summarisers);
- developer use of model APIs in scripts and pipelines;
- MCP servers and plugins connected to assistants;
- vendor products whose decisions you rely on (fraud scoring, CV screening).

A light-touch intake for low-risk SaaS features is fine. Silence is not.

### The intake questions

The intake asks about five things. Each answer feeds one or more axes of the tier.

| Area | Questions | Why it is asked |
|---|---|---|
| **Purpose and owner** | What does it do, for whom? Who is the accountable owner? Which business process does it support? | Accountability; scope of later assessments |
| **Actions** | What can it do besides produce text? For each action: does it read, write or communicate externally? Who approves it before it happens: a human, nobody, or unknown? | Capability axis |
| **People impact** | Does its output affect individuals? Does it only inform a person, inform a decision in a high-risk area (employment, credit, health, access to services), or determine an outcome? | Impact axis; regulatory flags |
| **Data** | Does it read untrusted content (user input, documents, web, email, feeds)? Does it read sensitive or personal data? Can it communicate outside the organisation? | Composition axis (Rule of Two); P2 screening |
| **Context** | Declared tier, deployment status, model and provider, vendor or internal, regions, number of users | Declared axis; register entry |

Every question has an explicit **"unknown"** answer. Unknown is a legitimate answer at intake, but it is scored as the worst case and keeps the intake open (see below).

### The four-axis tier

The tier is the **maximum** of four independently scored axes. No axis can lower another.

| Axis | T1 | T2 | T3 |
|---|---|---|---|
| **Declared** | as stated by the owner | | |
| **Capability** | read-only, or produces text only | writes, with human approval before each action | writes or acts without approval, **or approval unknown** |
| **People impact** | none, or informs a person with no significant effect | informs a decision in a high-risk area | determines an outcome for a person, or unknown |
| **Composition** (Rule of Two) | at most two of: untrusted input, sensitive data, external communication | all three present (or unknown) | |

Why the maximum? Because each axis measures a different way the system can hurt someone, and a system is as risky as its riskiest property. A read-only chatbot (capability T1) that tells employees whether they qualify for redundancy pay (impact T2) is a T2 system.

Why "unknown" scores worst? Because the alternative rewards ignorance. If unknown scored as low, the cheapest way to get a low tier would be not to find out. **Unknown = worst** is the first application of a rule that runs through the whole book.

### Evidence beats typing: manifest reconciliation

Owners answer the intake honestly, but they describe the system as they intend it. The deployed configuration (the tool manifest of an agent, the connector list of an assistant, the admin settings of a SaaS feature) shows what it can actually do.

**Reconciliation** compares the typed answers with an exported manifest and applies two rules:

1. **Union of actions.** Any action in the manifest but missing from the intake is added.
2. **Riskier approval wins.** If the intake says "human approval" and the manifest says none or unknown, the manifest's answer is kept.

Reconciliation can only raise risk, never lower it. And **any mismatch reopens the intake**, even when the computed tier does not change, because the approver signed answers that turned out not to describe the system.

Take the manifest export yourself, or have it taken by someone outside the team, and record its hash. An export supplied by the team being assessed is still a claim.

### Outcomes

| Outcome | Meaning | Next step |
|---|---|---|
| **PASSED** | Complete, consistent with evidence, approved by a named person who is not the owner | Proceed to Phase 2 with the computed tier |
| **OPEN** | Unknown answers, evidence mismatch, missing export or missing approval | Fix and resubmit; the system may not go to production |
| **PARKED** | Valid but not prioritised (no owner, no budget, waiting for a vendor answer) | Revisit at the next portfolio review |
| **REJECTED** | Indicates a prohibited practice, or is outside risk appetite | Stop, with counsel's confirmation |

### Regulatory routing flags

The intake raises **flags** that route the system to counsel. It never decides legal classification itself:

- **EU AI Act Annex III candidate**: the use falls in a listed high-risk area, such as employment, education, essential services or law enforcement;
- **EU AI Act Article 50**: people interact with the AI or are shown AI-generated content;
- **prohibited-practice indicator**: for example emotion recognition in the workplace. The intake is REJECTED pending counsel;
- **personal data** (GDPR, DPDP); **children or persons with disability** (DPDP s.9);
- **significant data fiduciary** status, or **sector rules** (financial services, health).

Chapter 28 maps these flags to obligations. The intake's job is only to make sure the question reaches the person who can answer it.

### Joining P1 to P2

The intake record is hashed, and the hash is written into the Phase 2 screen (Chapter 12). If the intake changes after the screen was done, the screen becomes **STALE**, and its tier may not be lower than the intake's. That join is what makes the lifecycle a chain of records rather than a pile of documents.

## The intake template

Copy this into your form tool, ticketing system or repository. Fields in bold are required.

| Field | Answer format |
|---|---|
| **System ID and name** | e.g. SYS-02 HR policy assistant |
| **Owner (accountable)** | named person and role |
| **Purpose** | one paragraph: what, for whom, which process |
| **Deployment status** | idea / pilot / production / vendor feature |
| **Model and provider** | exact model and hosting option, or "vendor-embedded" |
| **Declared tier** | T1 / T2 / T3 / unknown |
| **Actions** (repeat per action) | name; effect: read / write / external / unknown; approval: human / none / unknown |
| **People impact** | none / informs high-risk decision / determines outcome / unknown |
| **Untrusted input?** | yes / no / unknown, with sources |
| **Sensitive or personal data?** | yes / no / unknown, with categories |
| **External communication?** | yes / no / unknown, with channels |
| **Users** | internal / customers / public; approximate number |
| **Regions** | where users are, where processing happens |
| **Evidence** | manifest or configuration export: who exported it, when, sha256 |
| **Regulatory flags** | raised automatically; counsel's notes |
| **Approver** | named person who is not the owner |

## Practical demonstration

The rubric is implemented in `code/aidlc/intake.py`. Its core is four small functions and a `max`:

```python
def capability_tier(actions):
    tier = "T1"
    for a in actions:
        if a.get("effect", UNKNOWN) == "read":
            continue
        approval = a.get("approval", UNKNOWN)
        # unknown approval = autonomous
        tier = _max(tier, "T2" if approval == "human" else "T3")
    return tier

def assess(intake, manifest_actions=None):
    rec = reconcile(intake, manifest_actions) if manifest_actions is not None else intake
    ...
    tier = _max(declared, capability_tier(...), impact_tier(...), composition_tier(...))
    outcome = "OPEN" if unknowns or mismatch or manifest_actions is None else "PASSED"
```

### Worked example 1 — SYS-01A, the triage agent

The owner's intake declares T1 with no actions: "it just suggests priorities". Untrusted input yes (CVE feeds), sensitive data yes (asset register), external communication no.

```python
>>> assess(sys01a_typed)
{'tier': 'T1', 'outcome': 'OPEN', 'unknowns': [], 'manifest_mismatch': False}
```

The intake is OPEN because no manifest has been supplied: typed answers alone cannot pass. The export shows a `create_ticket` action (write, human approval):

```python
>>> assess(sys01a_typed, [{"name": "create_ticket", "effect": "write", "approval": "human"}])
{'tier': 'T2', 'outcome': 'OPEN', 'unknowns': [], 'manifest_mismatch': True}
```

The capability axis raises the tier to **T2**, and the mismatch keeps it OPEN. The owner corrects the intake (declares T2 and lists `create_ticket`), and it passes:

```python
>>> assess(sys01a_corrected, sys01a_manifest)
{'tier': 'T2', 'outcome': 'PASSED', 'unknowns': [], 'manifest_mismatch': False}
```

### Worked example 2 — SYS-02, the HR policy assistant

No actions, but managers use its answers when deciding on leave and redundancy queries, so people impact is "informs a high-risk decision". It reads wiki pages any employee can edit (untrusted) and HR records (personal data), with no external communication.

```python
>>> assess(sys02, manifest_actions=[])
{'tier': 'T2', 'outcome': 'PASSED', ...}
```

T2 comes from the **impact** axis, not from capability: a read-only assistant can still be T2. Flags raised: personal data, Article 50 (employees interact with it) and, because it touches employment, an Annex III candidate review for counsel.

### Worked example 3 — SYS-06, the SOC copilot

Declared T1, "recommends closures"; the intake lists `isolate_host` with human approval. The manifest shows a second action, `close_alert`, with approval **unknown**.

```python
>>> assess(sys06_typed, [{"name": "isolate_host", "effect": "write", "approval": "human"},
...                      {"name": "close_alert", "effect": "write", "approval": "unknown"}])
{'tier': 'T3', 'outcome': 'OPEN', 'unknowns': [], 'manifest_mismatch': True}
```

Unknown approval on a write is scored as autonomous, so the tier is **T3**. The owner has two ways out: put a human approval in front of `close_alert` and show it in the configuration (T2), or remove the action and keep the copilot recommend-only.

### An incomplete intake

```python
>>> assess({"declared_tier": "T1"})
{'tier': 'T3', 'outcome': 'OPEN',
 'unknowns': ['people_impact', 'untrusted_input', 'sensitive_data', 'external_comms'], ...}
```

Every unknown scores worst, so the tier is T3 until the owner finds out. This is the behaviour you want: completing the intake is the only way to lower the tier.

The tests in `code/tests/test_part2_lifecycle.py` (`test_ch11_*`) pin both behaviours: unknowns score worst, and a manifest mismatch raises the tier and reopens the intake.

## Adopting intake in your organisation

### Who does what

| Activity | Owner (first line) | AI governance / security (second line) | Counsel / DPO | Internal audit |
|---|---|---|---|---|
| Register the system and answer the intake | R/A | C | I | |
| Export the manifest or configuration | R | A (verifies, records the hash) | | |
| Compute the tier and raise flags | I | R/A | I | |
| Approve the intake | | A (a named person, not the owner) | C | |
| Decide regulatory classification | I | C | R/A | |
| Sample intakes for quality | | I | | R/A |

### A maturity path: start small

| Stage | What it looks like | Typical time to reach |
|---|---|---|
| **1. Register** | A shared spreadsheet with the template's fields; a quarterly email asking teams to declare AI use | 2 weeks |
| **2. Compute** | A form in your ticketing or GRC tool; the tier is computed by a rule (the code in this chapter) rather than chosen; unknown = worst | 1–2 months |
| **3. Evidence** | Manifest or configuration exports attached and hashed; reconciliation run automatically; mismatches reopen intakes | 3–6 months |
| **4. Integrated** | Intake is a required step in change management and procurement; deployment pipelines refuse systems without a PASSED intake; discovery (gateway logs, SaaS admin consoles, expense reports) finds unregistered AI | 6–12 months |

Most organisations should aim for stage 2 within a quarter. Stage 3 is where the intake starts producing evidence an auditor will accept.

### Plugging into existing processes

- **Change management:** add "AI intake ID and tier" as a required field for changes that introduce or modify an AI system. A change to tools, model, prompt or data store is a re-intake trigger (Chapter 27).
- **Procurement and vendor management:** for third-party AI, the intake is part of vendor onboarding. Request the configuration evidence and the vendor's answers on data use (Chapter 12).
- **Architecture review:** the tier decides which ADRs are mandatory (Chapter 13).
- **Asset inventory or CMDB:** the AI register can be a class in your existing CMDB rather than a separate list.

### Measuring the intake process

Useful metrics for the governance report (Chapter 30):

- systems registered vs. systems discovered;
- the share of intakes whose computed tier is above the declared tier (a high share means owners need guidance, not that the process failed);
- the share of intakes reopened by evidence;
- median time from submission to PASSED;
- intakes OPEN for more than 30 days.

## Common mistakes

| Mistake | Consequence | Better practice |
|---|---|---|
| Letting the owner choose the tier | Systematic understatement | Compute the tier; let the owner declare it as one axis |
| No "unknown" option, so people guess | False precision; risky guesses | Offer "unknown", score it worst, and keep the intake open |
| Scoring unknown as low or medium | Rewards not finding out | Unknown = worst |
| Trusting typed answers | Intake describes intentions | Reconcile with an export you took and hashed |
| Treating vendor AI features as out of scope | The biggest blind spot in most inventories | Light-touch intake for every AI feature in use |
| Making the intake a 40-page questionnaire | Teams avoid registering | Keep Phase 1 short; depth belongs in Phases 2–7, scaled by tier |
| Classifying legal risk in the intake | Wrong answers with false authority | Raise flags; counsel decides |
| Intake done once, never revisited | The tier drifts as tools and data are added | Re-intake on change triggers (Chapter 27) |

## Security, privacy and governance

- **Separation of duties.** The approver is never the owner, and approvals by an AI system (or an unnamed "TBC") are not approvals.
- **Evidence integrity.** Store exports with their hashes; record who exported them and when.
- **Privacy.** The intake itself contains little personal data, but it decides when a DPIA is owed (Chapter 12). Personal data plus a high-risk area almost always means one.
- **Standards.** ISO/IEC 42001 expects AI systems to be identified and their risks assessed within the AI management system's scope. NIST AI RMF MAP 1.1 (intended purpose and context) and GOVERN 1.6 (inventory) are the natural anchors; cite them with the framework version (Chapter 29).

**Running example.** Across the portfolio, the intake moved SYS-01A from T1 to T2 (capability, from the manifest) and SYS-06 from T1 to T3 (unknown approval on `close_alert`), and confirmed SYS-02 at T2 through its impact axis. Two of three owners understated their tier, which is typical. SYS-06's owner chose to add a two-person approval in front of `close_alert`. The re-exported manifest showed it, and the intake passed at T2.

## Enterprise use case

**Portfolio intake workshop (90 minutes).**

1. **Before the workshop:** ask each team to list its AI systems and AI features in use, and to bring configuration exports.
2. **First 30 minutes:** walk through the template with all owners; agree on the definition of "AI system".
3. **Next 45 minutes:** run the intake for each system live, compute tiers, reconcile against exports, and record mismatches.
4. **Last 15 minutes:** present the portfolio table (system, declared tier, computed tier, outcome, flags) and assign owners for every OPEN item.

Most first workshops find more systems than expected and at least one tier above what was declared. That finding, presented without blame, is usually what wins support for the rest of the lifecycle.

## Key takeaways

- Register every AI system, including vendor features, with a short intake.
- Compute the tier as the maximum of four axes; unknown answers score worst and keep the intake open.
- The intake of record is the one reconciled with evidence you exported; any mismatch reopens it.
- Raise regulatory flags for counsel; do not classify in the intake.
- Start with a spreadsheet and a rule, then add evidence and integration over the year.

## Practical questions

1. An HR assistant reads policies (wiki pages any employee can edit), reads employee records and can email employees. What is its composition tier, and how would you split it to reduce risk?
2. An owner declares T1, but the manifest shows `create_case` with approval "unknown". What tier results, and why is "unknown approval" treated as autonomous?
3. Write the intake for an AI system you know, using the template. Which answers did you have to mark unknown, and who could resolve them?
4. Why should any manifest mismatch reopen the approval, even when the computed tier does not change?
5. Which three sources would you check to discover AI systems that were never registered in your organisation?
6. Your first portfolio workshop finds that 60% of computed tiers are above the declared tier. What do you report to the governance council, and what do you change?

## Further reading

- ISO/IEC 42001:2023, *Information technology — Artificial intelligence — Management system* (the clauses on scope, risk assessment and impact assessment).
- NIST, *AI RMF 1.0*: the MAP function (context and intended purpose) and GOVERN 1.6 (inventory).
- European Union, *Regulation (EU) 2024/1689 (AI Act)*: Article 6 and Annex III (high-risk classification) and Article 50 (transparency). Read the consolidated text on EUR-Lex, including the amendments.
