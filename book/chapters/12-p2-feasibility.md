# Phase 2: Feasibility and the Privacy/AI Impact Screen

**Learning objective.** Screen each system version and each data element before build: decide what data the model really needs, how each element is treated, what the provider's terms mean for it, and which full assessments (DPIA, AI impact assessment) are owed. Then back every minimisation claim with a control that enforces it at runtime and an evaluation that proves it did not break the decision. By the end of the chapter you should be able to run a P2 screen for any AI use case in under an hour and explain why "we will minimise data" is a claim until code enforces it.

**Before you start.** Read Chapters 4, 5 and 11. Familiarity with GDPR or India's DPDP Act concepts (personal data, lawful basis, purpose limitation) helps; the essentials are explained here. Everything runs offline.

**What you will build.** A minimisation step that replaces a confidential identifier with a label derived from a local register (unregistered means the riskiest label), an allow-list and tripwire that block anything unexpected from leaving, a drop-versus-derive evaluation showing why dropping a decision field is a safety regression, and a provider-terms check that reads unknown answers as the worst case.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 30 minutes hands-on · **Prerequisites:** Chapters 4, 5 and 11.

1. What feasibility means for an AI system: value, data, cost and risk
2. The per-element screen: classification, treatment, purpose, retention, destination
3. Derive, don't drop
4. Minimisation of a decision field needs evaluation evidence
5. Provider terms: training, retention, region, sub-processors
6. Which assessments are owed: DPIA, AI impact assessment, DPDP duties
7. Runtime enforcement: allow-list and tripwire
8. Hands-on: derive, block, compare, screen a provider
:::

::: keyterms
- **Data element**: one field or store that the system reads or sends, screened on its own.
- **Treatment**: what happens to an element: sent in clear, dropped, derived, or sent as a count only.
- **Derived label**: a low-sensitivity label computed locally from a sensitive value (hostname → asset tier).
- **Decision field**: an element that the model's decision depends on.
- **DPIA**: data protection impact assessment, required under GDPR for likely high-risk processing.
- **AI impact assessment**: an assessment of an AI system's effects on people and society (guidance in ISO/IEC 42005).
- **Allow-list**: the only fields permitted to leave; everything else is blocked.
- **Tripwire**: a final scan of the outbound payload for things that must never leave.
:::

::: realworld
**A regulator's view of "we used the data to train it".** On 30 March 2023, Italy's data protection authority, the Garante, temporarily blocked ChatGPT in Italy, citing a data breach and concerns about the legal basis for processing. On 20 December 2024 it announced a €15 million fine (Decision No. 755 of 2 November 2024). It found that OpenAI had processed users' personal data to train ChatGPT without an adequate legal basis, breached transparency obligations, failed to notify the authority of a March 2023 data breach, and lacked age verification to protect children under 13. It also ordered a six-month public information campaign on radio, TV, newspapers and the internet about how ChatGPT uses personal data and how people can object, using a new power for the first time. OpenAI called the decision disproportionate and appealed; in March 2026 the Tribunal of Rome upheld the appeal (judgment No. 4153/2026), and the decision was temporarily removed from the Garante's website.

Whatever the final legal outcome, the questions the regulator asked are the ones every P2 screen must answer *before* build: what personal data goes in, on what lawful basis, who is told, how long it is kept, and whether it is used for training.

*Sources: Garante per la protezione dei dati personali, press release of 20 December 2024 and later note (garanteprivacy.it, docweb 10085432); Euronews, 20 December 2024. Checked 20 December 2026.*
:::

## Why this matters

Feasibility reviews for AI often stop at two sentences: "the use case is valuable" and "we will minimise data". Both are claims. P2 turns them into records that can be checked.

The lab behind this chapter found the uncomfortable side of minimisation. Version 1 of SYS-01A's screen said "drop image names and paths, not needed", which sounds like good privacy practice. On the mock model, it **halved P1 recall**: without the asset information, the model could no longer tell a critical server from a test box. Minimisation that removes decision-relevant facts is a safety regression. The fix was not to send more data; it was to send a *derived* fact instead (Section "Derive, don't drop").

P2 is also where cost and feasibility meet. A system that is secure but costs more per decision than the work it replaces, or needs data you have no lawful basis to send, is not feasible. Better to learn that before the build.

## Core concepts

### What feasibility covers

| Question | Evidence |
|---|---|
| **Value**: does it solve a real problem better than the current process? | Baseline measure of the current process; target |
| **Data**: is the data needed available, of adequate quality, and lawful to use? | The per-element screen |
| **Provider**: do the provider's terms fit the data? | Training, retention, region and sub-processor answers, with contract references |
| **Cost**: what does a decision cost, at expected volume? | Token estimate × current price (Chapter 4), plus review time |
| **Risk**: which full assessments are owed? | DPIA, AI impact assessment, sector duties |
| **Exit**: can we change provider? | Exit plan (Chapter 13) |

### The per-element screen

P2 screens **each data element** for **each version** of the system, not "the project". For every element the record states:

- **classification**: public, internal, confidential, secret (or personal / special-category for privacy);
- **treatment**: `clear`, `drop`, `derived` or `count-only`;
- **purpose**: why the decision needs it;
- **retention**: how long it may be kept, by you and by the provider;
- **destination**: where it goes (model provider, logs, cache, evaluation set).

A few **blocking rules** apply automatically:

- **Secrets never leave** the boundary, except as counts ("3 credentials found"), never values.
- **Unknown provider training terms are read as "trains on inputs".** "We think they don't" is not an answer; the contract clause is.
- **Missing retention terms block** until they are known.
- **A new version reopens the screen.** Adding a field, a store or a provider is a new element.

| Element | Classification | Treatment | Purpose | Destination |
|---|---|---|---|---|
| `cve_id` | Public | clear | Identify the finding | Provider |
| `cvss` | Public | clear | Severity fact | Provider |
| `hostname` | Confidential | **derived** → `asset_tier` | Asset criticality | Provider (tier only) |
| `description` | Public (vendor text, untrusted) | clear, spotlighted | Context | Provider |
| `owner_email` | Personal | drop | Not needed for priority | — |
| Credentials found in scan | Secret | count-only | Severity signal | Provider (count) |

### Derive, don't drop

When a sensitive identifier carries a fact the decision needs, **replace the identifier with a derived label from a local source**. The hostname `pay-core-01.corp.internal` is confidential; the fact the model needs is "this asset is critical". So the minimisation step looks the hostname up in the asset register and sends `asset_tier: critical`.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[hl,text width=2.6cm] (raw) at (0,0) {hostname:\\pay-core-01.corp.internal\\\tiny confidential};
  \node[ok,text width=2.2cm] (reg) at (3.6,1.3) {Asset register\\\tiny local, declared source};
  \node[bx,text width=2.4cm] (der) at (3.6,0) {derive()\\\tiny unregistered = critical};
  \node[ok,text width=2.2cm] (lab) at (7.0,0) {asset\_tier: critical\\\tiny low sensitivity};
  \node[bx,text width=2.2cm] (out) at (10.2,0) {Allow-list +\\tripwire};
  \node[dk,text width=1.8cm] (prov) at (10.2,-1.6) {Provider};
  \node[hl,text width=2.2cm] (blk) at (7.0,-1.6) {Blocked: nothing\\leaves; human told};
  \draw[ar] (raw) -- (der); \draw[ar] (reg) -- (der); \draw[ar] (der) -- (lab); \draw[ar] (lab) -- (out);
  \draw[ar] (out) -- node[lb]{clean} (prov);
  \draw[dar] (out) -- node[lb]{extra field or match} (blk);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: derive, don't drop. A confidential hostname, pay-core-01.corp.internal, goes into a derive step that looks it up in the local asset register; an unregistered asset gets the riskiest label. The output is a low-sensitivity label, asset\_tier critical, which passes an allow-list and tripwire. A clean payload goes to the provider; an extra field or a tripwire match blocks the request, so nothing leaves and a human is told.
:::

Three rules keep derivation honest:

1. **A declared local source.** The label comes from a named system you control (the asset register, the HR directory), recorded in the screen.
2. **Few, low-classification labels.** At most about eight values, none of which identifies an individual or system on its own.
3. **Fail to the riskiest label.** An identifier missing from the register gets the label that triggers the most protective behaviour: for triage, `critical`. This is the same "unknown counts as worst" rule as Chapter 5's floor, applied to data.

### Minimising a decision field needs evaluation evidence

Removing a field that the decision depends on can silently break the decision. So the rule is: **any minimisation of a decision field must be backed by an evaluation** comparing modes (raw, drop, derive) on the golden set, with a paired test (Chapter 18). A regression on the safety slice (P1 recall) blocks P2.

Adding a field does not need this test, because it cannot reduce what the model knows. It needs the privacy screen instead: classification, purpose and lawful basis.

### Provider terms

Every element marked "Provider" is disclosed to a third party. Before real data, the screen records the provider's answers, with contract references:

| Question | Worst-case reading if unknown |
|---|---|
| Are inputs or outputs used to train models? | Yes |
| How long are inputs, outputs and logs retained? | Indefinitely (blocks) |
| Where is data processed and stored? | Outside your permitted regions |
| Which sub-processors handle it? | Unknown parties |
| Is there a zero-retention or enterprise option, and is it switched on for this account? | No |

Provider terms change. Record the date you checked and the document version, and re-check at every review (Chapter 27).

### Which assessments are owed

The screen decides which full assessments are **owed**. It does not pretend to be them.

- **AI impact assessment**: at T2 and above in this book's defaults, using ISO/IEC 42005 as guidance; it considers effects on people and groups, not just data.
- **DPIA**: when processing of personal data is likely high risk. The European Data Protection Board's guidance lists criteria (such as evaluation or scoring, automated decisions with significant effect, sensitive data, vulnerable subjects, innovative technology); meeting two or more usually means a DPIA is needed.
- **India's DPDP Act**: notice and consent duties, additional obligations for significant data fiduciaries, and specific rules for children's data (Chapter 28).
- **Sector rules**: financial, health or employment rules may add assessments.

The screen records *which* assessments are owed and links them when complete; release requires them where the spine says so.

### Runtime enforcement

A screen that says "hostnames are never sent" is a claim. The control is code on the outbound path:

- **Allow-list of fields.** Only the fields the screen approved may leave. Any other field blocks the request.
- **Tripwire over the final payload.** A scan of the serialised payload for things that must never leave: credential shapes (cloud keys, private keys, tokens), internal hostnames, client identifiers. A hit blocks.
- **Fail closed.** On a block, nothing leaves, the decision routes to a human (Chapter 5), and the event is logged as a finding.

The tripwire catches what the allow-list cannot: sensitive values *inside* an allowed field, such as a hostname pasted into the vendor description.

::: tryit
Take a prompt you have seen in a real AI feature (a support bot, a summariser). List every piece of data in it, and for each, write one of `clear`, `drop`, `derived` or `count-only`. Which ones does the task actually need?
:::

## Practical demonstration

### Step 1: Derive from the register

```python
from solutions import ch12
ch12.q2_derive()
# {'AST-100': 'critical', 'AST-300': 'low', 'AST-999': 'critical'}
```

AST-999 is not in the register, so it gets the riskiest label.

### Step 2: Allow-list and tripwire

```python
ch12.q3_outbound()
# {'clean': 'sent', 'extra_field': 'blocked', 'hostname_in_text': 'blocked',
#  'aws_key_in_text': 'blocked'}
```

### Step 3: Drop versus derive

On a small synthetic golden set, with a mock model that uses the asset tier when it has it:

```python
ch12.q4_drop_vs_derive()
# {'raw': 1.0, 'drop': 0.33, 'derive': 1.0}
```

Dropping the field loses two thirds of the P1 findings; deriving keeps them all without sending the hostname. On real data you run this comparison on the full golden set with repeats and a paired test (Chapter 18), but the shape of the result is the same as the lab's.

### Step 4: Screen a provider's terms

```python
ch12.q5_provider_screen({"trains_on_inputs": None, "retention_days": 30, "region": "eu"})
# ['treated as training on inputs: get the contract clause']
```

### Minimisation, annotated

From `code/aidlc/minimise.py`.

```python
ALLOWED_FIELDS = {"cve_id", "cvss", "asset_tier", "description"}               # (1)
TRIPWIRES = [re.compile(p) for p in (
    r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"\b[a-z0-9-]+\.corp\.internal\b", r"ghp_[A-Za-z0-9]{36}")]                # (2)

def derive(finding: dict, register: dict) -> dict:
    tier = register.get(finding.get("asset_id"), {}).get("tier", "critical")  # (3)
    return {"cve_id": finding["cve_id"], "cvss": finding["cvss"],
            "asset_tier": tier, "description": finding.get("description", "")}  # (4)

def outbound(payload: dict) -> dict:
    extra = set(payload) - ALLOWED_FIELDS
    if extra:                                                                  # (5)
        raise Blocked(f"fields not on the allow-list: {sorted(extra)}")
    text = " ".join(str(v) for v in payload.values())
    for t in TRIPWIRES:                                                        # (6)
        if t.search(text):
            raise Blocked(f"tripwire {t.pattern!r} matched the outbound payload")
    return payload
```

1. The allow-list is the P2 screen's "Provider" column, in code. Changing it is changing the screen.
2. Tripwire patterns cover AWS access keys, private keys, internal hostnames and GitHub tokens. Each organisation adds its own identifier shapes.
3. **Derive, fail to riskiest**: an asset missing from the register is `critical`.
4. The payload is built from named fields only. The asset ID and hostname never enter it.
5. An unexpected field blocks the whole request, rather than being silently dropped: a new field means the screen is out of date.
6. The tripwire scans the *final serialised* text, so it catches sensitive values inside allowed fields.

::: troubleshoot
- **Everything is blocked by the tripwire**: a pattern is too broad for your data; test patterns against a sample of real (approved) payloads and tighten them, but never remove the block-on-match behaviour.
- **`Blocked: fields not on the allow-list`** after a code change: the payload gained a field. Update the screen first, then the allow-list.
- **Derived labels are always `critical`**: the register lookup key does not match (for example `ast-100` versus `AST-100`); normalise identifiers before lookup.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| "We will minimise data" with no control | A claim, not a control | Allow-list and tripwire on the outbound path |
| Dropping decision fields for privacy | Silent safety regression | Derive a label, and prove it with a paired evaluation |
| Screening the project once | New fields and stores arrive unscreened | Screen each version and each element |
| Accepting "the provider doesn't train on our data" verbally | Terms differ by plan and change over time | Record the contract clause, plan and date |
| Treating the screen as the DPIA | Under-assesses high-risk processing | The screen says which assessments are owed |
| Secrets sent "just for context" | Secrets leave the boundary | Secrets as counts only |
| Ignoring cost until launch | Infeasible systems get built | Cost per decision at expected volume in P2 |

## Security, privacy and governance

- **An unverified "no training on inputs" answer is treated as "may train."** Ask for the contract clause and the plan it applies to.
- **Feasibility includes cost.** A system that is secure but costs more than its budget is not feasible.
- **Lawful basis and transparency** are decided here for personal data: what basis applies, what users are told, and how they can object (GDPR Articles 6, 13–14 and 21; DPDP notice and consent).
- **Cross-border transfers.** Provider region and sub-processors decide whether transfer rules apply (Chapter 28).
- **Frameworks.** The screen evidences ISO/IEC 42001's AI system impact assessment requirement in part, and the NIST AI RMF MAP function (context and data); ISO/IEC 42005 gives detailed guidance for the full impact assessment.

**Running example.** For SYS-01A, the hostname field is replaced by `asset_tier` derived from the register. The drop-versus-derive comparison on the golden set shows that dropping the field loses P1 recall while deriving does not, so derive is the approved treatment. The provider's enterprise terms (no training on inputs, 30-day retention, EU processing) are recorded with the contract clause and the date checked.

::: foryou
**CISO or DPO:** require a per-element screen and a provider-terms record for every AI feature, and treat "unknown" answers as the worst case. **Security architect:** put the allow-list and tripwire in a shared outbound gateway for all model calls, not in each application. **Engineer:** derive labels from declared local sources, fail to the riskiest label, and add a paired evaluation whenever you remove a decision field. **Auditor:** compare the screen's "Provider" column with the gateway's allow-list; any difference is a finding.
:::

## Enterprise use case

**The one-hour P2 workshop for a SOC copilot.** List every field the copilot would send to the model provider, then for each ask four questions:

1. Is it needed for the decision? (If not, drop it.)
2. Can it be derived instead? (Hostname → tier; user → role; IP → zone.)
3. What does the tripwire do if it appears anyway?
4. What do the provider's terms say about it (training, retention, region)?

Finish by recording which full assessments are owed and by whom. Teams that run this workshop before build usually remove a third of the fields they planned to send, and find one secret that was about to leave.

## Key takeaways

- Screen versions and elements, not projects; unknown provider terms are the worst case.
- Derive labels instead of dropping facts, fail to the riskiest label, and prove it with an evaluation.
- Dropping a decision field needs evaluation evidence; adding a field needs the privacy screen.
- The screen says which full assessments are owed; it is not the DPIA or the AI impact assessment.
- A screen without an enforcing control is a claim: allow-list plus tripwire, failing closed.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch12.py`; answers and hints are in Appendix D._

1. **[P, 15 min]** Choose three fields from a real prompt you have seen. Classify each and pick a treatment. Which are needed for the decision?
2. **[E, 10 min]** Run `derive` for a registered and an unregistered asset. Then design the derived-label set for "user identity" in an HR assistant. What is the fail-closed default?
3. **[E, 15 min]** Write two tripwire patterns for your organisation's identifiers, and test them with `outbound`. What false positives do you expect?
4. **[E, 15 min]** Run the drop-versus-derive comparison. Why does dropping a field require evaluation evidence, when adding a field does not?
5. **[E, 10 min]** Screen a provider whose training answer is unknown. Which findings appear, and what evidence closes each?
6. **[D, 20 min]** For SYS-02, the HR assistant, list which full assessments are owed (DPIA, AI impact assessment, DPDP duties) and why.

## Further reading

_All links checked on 20 December 2026._

- Garante per la protezione dei dati personali, press release on the OpenAI decision, 20 December 2024, and later note on the Rome Tribunal judgment (garanteprivacy.it).
- European Data Protection Board, *Guidelines on Data Protection Impact Assessment (WP248 rev.01)* (edpb.europa.eu).
- ISO/IEC 42005:2025, *AI system impact assessment* (iso.org).
- Ministry of Electronics and IT, India, *Digital Personal Data Protection Act, 2023* and *DPDP Rules, 2025* (meity.gov.in).
- UK Information Commissioner's Office, *Guidance on AI and data protection* (ico.org.uk).
