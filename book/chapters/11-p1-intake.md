\part{The Lifecycle, Phase by Phase}

# Phase 1: Intake and Risk Tiering

**Learning objective.** Run an AI use-case intake that an organisation can adopt this quarter: which questions to ask, how to compute a risk tier instead of trusting the declared one, how to check answers against evidence, what the outcomes mean, who does what, and how to start small and mature.

**Before you start.** Read Chapter 1 (context, tools, RAG) and Chapter 3 (tiers and the lifecycle spine). Chapters 6 and 9 help with the capability questions but are not required.

**What you will build.** A completed intake for each of the three running examples, a computed tier for each, and an evidence check that catches an understated intake. Along the way you will produce an intake form you can copy, a scoring rubric, a workflow and a RACI.

::: roadmap
**Level:** beginner to intermediate · **Time:** about 40 minutes reading, 30 minutes hands-on, plus a 90-minute workshop if you run one · **Prerequisites:** Chapters 1 and 3.

1. What an intake is for, and what counts as an AI system
2. The intake questions and the four-axis risk tier
3. Checking answers against evidence (reconciliation)
4. Outcomes, regulatory flags, disputes and exceptions
5. Hands-on: three worked examples and the full scoring code
6. Adopting intake: roles, a maturity path and integration with existing processes
:::

::: keyterms
- **Intake**: a short registration of an AI system that computes its risk tier.
- **Risk tier** (T1–T3): advisory; acts with human approval; autonomous or outcome-determining (Chapter 3).
- **Manifest**: the deployed configuration listing what an AI system can do (an agent's tool list, an assistant's connectors, a SaaS feature's admin settings).
- **Reconciliation**: comparing typed answers with the manifest and keeping the riskier answer.
- **Rule of Two**: a system should not combine untrusted input, sensitive data and external communication (Chapter 6).
- **SaaS admin console**: the administration settings of a cloud application, where AI features are switched on.
- **Annex III**: the list of high-risk use areas in the EU AI Act (Chapter 28).
- **DPDP**: India's Digital Personal Data Protection Act 2023.
- **RACI**: Responsible, Accountable, Consulted, Informed.
- **CMDB**: configuration management database.
:::

::: realworld
**AI use arrives before governance.** In April 2023, Samsung engineers uploaded internal source code to ChatGPT. In early May, an internal memo reported by Bloomberg told staff that the company was temporarily restricting the use of generative AI tools while it put security measures in place. The tools were already in use; nobody had registered or assessed them. An intake process exists so that the first time security hears about an AI tool is not after data has left.

**"Only a risk score" can determine people's lives.** The Dutch tax administration used a risk-classification model for childcare-benefit applications that treated non-Dutch nationality as a risk indicator. Tens of thousands of parents were wrongly ordered to repay benefits. The Rutte cabinet resigned in January 2021 over the scandal, and in December 2021 the Dutch data protection authority fined the tax administration €2.75 million. A system that "only flags applications for review" can still determine outcomes for people. That is why this chapter's people-impact axis looks at effects, not at how the owner describes the system.

*Sources: Bloomberg and CSO Online, 2 May 2023; netzpolitik.org, 6 January 2022; Amnesty International, "Xenophobic Machines", October 2021. Checked 20 December 2026.*
:::

## Why this matters

Every later phase depends on the tier. It decides which records are required (Chapter 3), how strict the evaluation thresholds are (Chapter 19), whether a third signer is needed at release (Chapter 22) and how often the system is reviewed (Chapter 27). Get the tier wrong and the whole lifecycle is calibrated to the wrong risk.

Three things go wrong in organisations without a proper intake:

1. **AI arrives unregistered.** Teams switch on an AI feature in a SaaS product, call a model API from a script, or connect an MCP server to an assistant. Nobody records it, so nobody governs it (Chapter 30).
2. **Owners describe intentions, not capabilities.** "It only suggests" is the most common answer, even when the deployed configuration lets it create records, send messages or close alerts. In this book's synthetic portfolio (a lab result, not an industry statistic) four of six systems understated their tier.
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

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,
  q/.style={draw=navy,fill=navysoft,rounded corners=2pt,text width=3.6cm,align=center,minimum height=0.8cm},
  t/.style={draw=okgreen,fill=tealsoft,rounded corners=2pt,minimum width=0.9cm,minimum height=0.6cm,font=\sffamily\bfseries\scriptsize},
  arr/.style={-Stealth,navy,line width=0.7pt}]
  \node[q] (a) {Any write or external action?};
  \node[q,below=0.55cm of a] (b) {Human approval before \emph{every} such action (shown in the manifest)?};
  \node[t,right=1.2cm of b,fill=ambersoft,draw=amber] (c3) {T3};
  \node[q,below=0.55cm of b] (c) {Determines an outcome for a person? (or unknown)};
  \node[t,right=1.2cm of c,fill=ambersoft,draw=amber] (i3) {T3};
  \node[q,below=0.55cm of c] (d) {Informs a decision in a high-risk area, or untrusted input + sensitive data + external comms all present?};
  \node[t,right=1.2cm of d] (t2) {T2};
  \node[q,below=0.55cm of d] (e) {Declared tier higher?};
  \node[t,right=1.2cm of e] (t1) {T1};
  \node[left=0.4cm of e,text width=2.4cm,align=right,text=inksoft] {else use the declared tier};
  \draw[arr] (a) -- node[left]{yes} (b);
  \draw[arr] (a.west) -- ++(-0.6,0) |- node[pos=0.25,left]{no} (c.west);
  \draw[arr] (b) -- node[above]{no / unknown} (c3);
  \draw[arr] (b) -- node[left]{yes (T2 at least)} (c);
  \draw[arr] (c) -- node[above]{yes} (i3);
  \draw[arr] (c) -- node[left]{no} (d);
  \draw[arr] (d) -- node[above]{yes} (t2);
  \draw[arr] (d) -- node[left]{no} (e);
  \draw[arr] (e) -- node[above]{no} (t1);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: a decision tree for the tier. If the system writes or acts externally without human approval for every action (or approval is unknown), it is T3. If it determines an outcome for a person, or its impact is unknown, it is T3. If it informs a decision in a high-risk area, or combines untrusted input, sensitive data and external communication, it is at least T2. Otherwise it is T1, unless the owner declared a higher tier. The tree gives the same result as taking the maximum of the four axes.
:::

::: tryit
Without looking at the worked examples below, put SYS-02 (a read-only HR assistant that managers consult on leave and redundancy questions) through the tree. Which question decides its tier?
:::

### Evidence beats typing: manifest reconciliation

Owners answer the intake honestly, but they describe the system as they intend it. The deployed configuration (the tool manifest of an agent, the connector list of an assistant, the admin settings of a SaaS feature) shows what it can actually do.

**Reconciliation** compares the typed answers with an exported manifest and applies two rules:

1. **Union of actions.** Any action in the manifest but missing from the intake is added.
2. **Riskier approval wins.** If the intake says "human approval" and the manifest says none or unknown, the manifest's answer is kept.

Reconciliation can only raise risk, never lower it. And **any mismatch reopens the intake**, even when the computed tier does not change, because the approver signed answers that turned out not to describe the system.

Take the manifest export yourself, or have it taken by someone outside the team, and record its hash. An export supplied by the team being assessed is still a claim.

::: tryit
Open `templates/intake-template.yaml`, leave every answer as `unknown` and score it (the command is in the file's header). The result is T3 and OPEN. Now fill it in for any AI tool you use at work and score it again.
:::

### Outcomes

| Outcome | Meaning | Next step |
|---|---|---|
| **PASSED** | Complete, consistent with evidence, approved by a named person who is not the owner | Proceed to Phase 2 with the computed tier |
| **OPEN** | Unknown answers, evidence mismatch, missing export or missing approval | Fix and resubmit; the system may not go to production |
| **PARKED** | Valid but not prioritised (no owner, no budget, waiting for a vendor answer) | Revisit at the next portfolio review |
| **REJECTED** | Indicates a prohibited practice, or is outside risk appetite | Stop, with counsel's confirmation |

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize,
  s/.style={draw=navy,fill=navysoft,rounded corners=3pt,minimum width=2.3cm,minimum height=0.8cm,align=center},
  lab/.style={fill=white,inner sep=1.5pt,font=\sffamily\tiny,align=center},
  arr/.style={-Stealth,navy,line width=0.8pt}]
  \node[s] (sub) at (0,0) {Submitted};
  \node[s] (rec) at (4,0) {Reconciled\\[-1pt]\tiny export attached};
  \node[s,draw=amber,fill=ambersoft] (open) at (8.6,0) {OPEN};
  \node[s,draw=amber,fill=white] (rej) at (0,-2.6) {REJECTED\\[-1pt]\tiny counsel confirms};
  \node[s,draw=okgreen,fill=tealsoft] (pass) at (4,-2.6) {PASSED\\[-1pt]\tiny to Phase 2};
  \node[s] (park) at (8.6,-2.6) {PARKED};
  \draw[arr] (sub) -- (rec);
  \draw[arr] (rec.east) -- node[lab,above=1pt]{unknowns or mismatch} (open.west);
  \draw[arr] (open.north) to[bend right=25] node[lab,above]{owner fixes and re-exports} (rec.north);
  \draw[arr] (rec) -- node[lab,right=2pt]{complete, consistent,\\independently approved} (pass);
  \draw[arr] (rec.south west) -- node[lab,left=2pt]{prohibited-practice\\indicator} (rej.north east);
  \draw[arr] (open) -- node[lab,right=2pt]{no owner\\or budget} (park);
  \draw[arr,dashed,okgreen] (pass.east) -- ++(1.3,0) |- node[lab,pos=0.25,right=2pt]{change trigger\\(Chapter 27)} ([yshift=-3mm]rec.east);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the intake workflow. A submitted intake is reconciled against an exported manifest. Unknown answers or mismatches make it OPEN until the owner fixes them and re-exports. A complete, consistent and independently approved intake is PASSED and moves to Phase 2. An intake with no owner or budget is PARKED. One showing a prohibited-practice indicator is REJECTED, with counsel confirming. A change trigger sends a PASSED intake back through reconciliation.
:::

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

### Disputes, exceptions and re-intake

**Disputes.** Owners sometimes disagree with a computed tier: "it says T3 but a human always checks". The answer is never to edit the tier. It is to change the evidence: show the human approval in the configuration, remove the action, or reduce the data. If the owner believes the *rubric* is wrong for a class of systems, they raise it with the governance council (Chapter 30), which may change the rubric for everyone, with a test that shows the effect.

**Exceptions.** A business may need to run a system before its intake can pass, for example during a pilot with an unanswered vendor question. Treat this as a time-boxed exception, never as a silent PASSED:

- approved by a named person who is not the owner;
- with a written reason, compensating controls (synthetic data only, restricted users, no write actions) and an expiry date (at most 90 days);
- recorded in the AI register.

**Re-intake.** A PASSED intake is re-run when any of these happen (Chapter 27): a new tool or action, a change of model or provider, a new data store or data category, a new user population (internal to customers), or the annual review date. Re-intake is usually quick because most answers carry over. Only the changed answers need fresh evidence.

## The intake template

Editable versions are in the repository's `templates/` folder: `intake-template.yaml` (scored automatically), `.csv` (for spreadsheets and GRC tools) and `.docx` (for workshops). Fields in bold are required.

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

### The complete scoring code, annotated

This is all of the scoring logic in `code/aidlc/intake.py`.

```python
TIERS = ("T1", "T2", "T3")
UNKNOWN = "unknown"

def _max(*ts):
    return max(ts, key=TIERS.index)                                   # (1)

def capability_tier(actions):
    tier = "T1"
    for a in actions:
        if a.get("effect", UNKNOWN) == "read":                        # (2)
            continue
        approval = a.get("approval", UNKNOWN)
        tier = _max(tier, "T2" if approval == "human" else "T3")      # (3)
    return tier

def impact_tier(impact):
    return {"none": "T1", "informs_high_risk_decision": "T2",
            "determines_outcome": "T3"}.get(impact, "T3")             # (4)

def composition_tier(untrusted, sensitive, external):
    vals = [v is True or v == UNKNOWN for v in (untrusted, sensitive, external)]
    return "T2" if all(vals) else "T1"                                # (5)

def reconcile(typed, manifest_actions):
    out = {a["name"]: dict(a) for a in typed.get("actions", [])}
    for m in manifest_actions:
        t = out.get(m["name"])
        if t is None or (t.get("approval") == "human" and m.get("approval") != "human"):
            out[m["name"]] = dict(m)                                  # (6)
    return {**typed, "actions": list(out.values())}

def assess(intake, manifest_actions=None):
    rec = reconcile(intake, manifest_actions) if manifest_actions is not None else intake
    unknowns = [k for k in ("declared_tier", "people_impact", "untrusted_input",
                            "sensitive_data", "external_comms")
                if rec.get(k, UNKNOWN) == UNKNOWN]                     # (7)
    tier = _max(rec.get("declared_tier") if rec.get("declared_tier") in TIERS else "T1",
                capability_tier(rec.get("actions", [])),
                impact_tier(rec.get("people_impact", UNKNOWN)),
                composition_tier(rec.get("untrusted_input", UNKNOWN),
                                 rec.get("sensitive_data", UNKNOWN),
                                 rec.get("external_comms", UNKNOWN)))
    mismatch = manifest_actions is not None and rec["actions"] != intake.get("actions", [])
    outcome = "OPEN" if unknowns or mismatch or manifest_actions is None else "PASSED"   # (8)
    return {"tier": tier, "outcome": outcome, "unknowns": unknowns, "manifest_mismatch": mismatch}
```

1. Tiers are ordered, so "the riskiest" is a simple maximum.
2. Read-only actions do not raise the capability tier. A missing `effect` is not "read": it falls through as unknown.
3. Only an explicit `"human"` approval gives T2. `"none"`, `"unknown"`, a typo like `"Human"` or a missing field all give T3. Strictness about spelling is deliberate: a control that depends on the right word must fail safe when the word is wrong.
4. Unrecognised or unknown impact scores T3.
5. The Rule of Two: if all three properties are present *or unknown*, the system is at least T2.
6. Reconciliation adds actions the owner did not list, and replaces a claimed human approval with the manifest's weaker one. Nothing in it can lower risk.
7. Unknown answers are collected so the owner knows exactly what to find out.
8. An intake can pass only with a manifest, no unknowns and no mismatch. The approver's sign-off is a separate step in your workflow tool.

::: realmodel
**Using a model to help, without letting it decide.** A model can draft intake answers from a system's description or design document, which saves owners time. The pattern keeps the rule from Chapter 1: *the model proposes, code disposes*.

```python
draft = client.messages.create(model=model, max_tokens=800, tools=[INTAKE_SCHEMA_TOOL],
          messages=[{"role": "user", "content": f"<doc>{design_doc}</doc> Draft the intake. "
                     "Answer 'unknown' for anything the document does not state."}])
answers = extract_tool_input(draft)                      # validate against the schema
result = intake.assess(answers, manifest_actions)        # code computes the tier
# a named human reviews the draft answers and approves the intake
```

Three rules: the model's draft is marked as a draft; anything it could not find stays `unknown` (scored worst); and the tier is always computed by code from the reviewed answers and the manifest, never taken from the model's text. The design document is untrusted input, so the drafting call gets no tools other than the schema.
:::

::: troubleshoot
- **An action you expected to be T2 scores T3**: check the spelling of `approval`. Only the exact value `human` counts, by design.
- **The intake stays OPEN although every answer is filled in**: either no manifest was supplied (`manifest_actions` is `None`), or the manifest lists an action the intake does not, under the same or a different name. Names must match exactly.
- **The YAML template fails to load**: indentation under `actions:` must be consistent; validate with any YAML linter.
- **Owners say the tier is "too high"**: see "Disputes, exceptions and re-intake" above. Change the evidence, not the tier.
:::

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

::: foryou
**CISO or DPO:** sponsor a two-week registration drive and the first portfolio workshop; report computed vs. declared tiers to the governance council. **Security architect:** own the rubric and the reconciliation step; take the manifest exports yourself. **Engineer or system owner:** keep your system's configuration exportable, and treat a tier as a description of capabilities you can change, not a grade. **Auditor:** sample PASSED intakes and re-perform the reconciliation from the stored export and hash.
:::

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

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your organisation. Worked solutions: `code/solutions/ch11.py`; answers and hints: Appendix D._

1. **[D, 15 min]** An HR assistant reads policies (wiki pages any employee can edit), reads employee records and can email employees. What is its composition tier, and how would you split it to reduce risk?
2. **[E, 10 min]** An owner declares T1, but the manifest shows `create_case` with approval "unknown". Compute the tier with `intake.assess`. Why is "unknown approval" treated as autonomous?
3. **[P, 30 min]** Write the intake for an AI system you know, using `templates/intake-template.yaml`, and score it. Which answers did you have to mark unknown, and who could resolve them?
4. **[C, 5 min]** Why should any manifest mismatch reopen the approval, even when the computed tier does not change?
5. **[P, 15 min]** Which three sources would you check to discover AI systems that were never registered in your organisation?
6. **[D, 15 min]** Your first portfolio workshop finds that 60% of computed tiers are above the declared tier. What do you report to the governance council, and what do you change?

## Further reading

_All links checked on 20 December 2026._

- ISO/IEC 42001:2023, *Artificial intelligence — Management system*: the clauses on scope, AI risk assessment and AI system impact assessment (iso.org).
- NIST, *AI RMF 1.0*: the MAP function (context and intended purpose) and GOVERN 1.6 (inventory) (nist.gov/itl/ai-risk-management-framework).
- European Union, *Regulation (EU) 2024/1689 (AI Act)*: Article 6 and Annex III (high-risk classification) and Article 50 (transparency). Use the consolidated text, with amendments, on EUR-Lex (eur-lex.europa.eu).
- Amnesty International, *Xenophobic Machines: discrimination through unregulated use of algorithms in the Dutch childcare benefits scandal*, October 2021 (amnesty.org).
