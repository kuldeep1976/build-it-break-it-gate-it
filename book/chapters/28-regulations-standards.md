\part{Governance and Leadership}

# Regulations and Standards

**Learning objective.** Know which regulations and standards shape an AI programme, what each one asks of you in practice, how to scope obligations per system rather than per organisation, and how the lifecycle records in this book provide the evidence. By the end of the chapter you should be able to produce an AI regulatory map for an organisation in half a day, and know exactly which questions belong to counsel.

**Before you start.** Read Chapters 3 (records), 11 (intake flags), 12 (P2 screen) and 14 (P4 inventory). No legal background is assumed. Everything runs offline.

**This chapter is orientation, not legal advice.** Every date and article below was checked against the sources named in the project notes in December 2026, and must be verified against the current official text before you rely on it. Regulations in this field change often; dates in particular have moved.

**What you will build.** A routing table that turns intake flags into obligations for counsel to confirm (with unknown flags sent to counsel, never to "no obligation"), a map from one lifecycle record to the several regimes it evidences, and a regulatory watch-list entry that refuses to exist without its source and check date.

::: roadmap
**Level:** beginner to intermediate · **Time:** about 40 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 3, 11, 12 and 14.

1. Why "are we compliant with the AI Act?" is the wrong first question
2. Law, standards and frameworks: what each is for
3. The landscape: EU AI Act, GDPR, India's DPDP Act, ISO/IEC 42001 and 42005, NIST AI RMF, OWASP
4. Scoping by system from intake flags
5. Record once, cite many times
6. The regulatory watch-list
7. Hands-on: route flags, map evidence, write a watch entry
:::

::: keyterms
- **Regulation**: law with binding obligations and penalties.
- **Standard**: a published specification; certifiable standards (ISO/IEC 42001) can be audited.
- **Framework**: voluntary guidance organising outcomes (NIST AI RMF).
- **High-risk AI system**: under the EU AI Act, a system in Annex I or Annex III categories, with specific obligations.
- **Provider / deployer**: under the EU AI Act, the developer placing a system on the market / the organisation using it.
- **Routing flag**: an intake answer that triggers a legal question for counsel.
- **Conformity assessment**: the AI Act procedure showing a high-risk system meets its requirements.
- **Certification**: an auditor's attestation that a management system meets a standard.
:::

::: realworld
**A fine for building the database, and a warning for its users.** On 3 September 2024, the Dutch Data Protection Authority announced a fine of €30.5 million on Clearview AI, the US company that built a facial-recognition database of more than 30 billion images of people scraped from the internet. It also imposed orders with penalties of up to €5.1 million in total if Clearview did not stop the violations. The authority found breaches of core GDPR provisions, including lawfulness, transparency and the duty to respond to access requests. Its chairman, Aleid Wolfsen, said: "Clearview breaks the law, and this makes using the services of Clearview illegal", warning that Dutch organisations using the service could themselves be fined; reports said the regulator was also considering holding the company's directors personally liable. Clearview said it did not offer its technology in the EU and called its practices lawful, but did not object to the decision.

Two lessons for an AI programme: data protection law already applies fully to AI systems, without waiting for AI-specific law; and **using** a non-compliant AI service can make the user liable too. Third-party AI belongs in the same regulatory map as your own.

*Sources: Jurist, 4 September 2024; Fortune and TechCrunch, 3 September 2024; Dutch DPA press release via the European Data Protection Board. Checked 20 December 2026.*
:::

## Why this matters

Security and privacy leaders are asked "are we compliant with the AI Act?" before anyone has an inventory of AI systems. There is no useful answer to that question at the organisation level, because obligations attach to **systems** and to **roles** (provider, deployer, data controller). A chatbot that answers HR questions, a CV-screening tool and a code assistant have entirely different obligations.

The useful answer is a **map**: which systems are in scope of which rule, which lifecycle record evidences which obligation, and which questions belong to counsel. This chapter builds that map, using the records you already produce.

## Core concepts

### Law, standards and frameworks

| Kind | Examples | What it does | Who decides |
|---|---|---|---|
| **Law** | EU AI Act, GDPR, India DPDP Act | Creates obligations and penalties | Regulators and courts; counsel interprets |
| **Certifiable standard** | ISO/IEC 42001 | Specifies a management system an auditor can certify | Certification bodies |
| **Guidance standard** | ISO/IEC 42005 | Explains how to do something well | You, as good practice |
| **Framework** | NIST AI RMF | Organises outcomes to achieve | You, voluntarily (sometimes contractually) |
| **Community guidance** | OWASP Top 10s | Shared vocabulary of threats | You |

**Law decides obligations. Standards show how you meet them, and certification shows that an auditor agreed.** ISO/IEC 42001 certification does not make a system conform to the EU AI Act, and AI Act conformity does not give you a certificate. They are complementary.

### The landscape (as checked December 2026)

| Instrument | Type | What it asks for, in practice | Evidence in this book |
|---|---|---|---|
| **EU AI Act** (Regulation (EU) 2024/1689, as amended by the Digital Omnibus) | Law | Prohibited practices; risk-based duties for high-risk systems (Annex I/III): risk management, data governance, logging, human oversight (Art 14), post-market monitoring (Art 72), serious-incident reporting (Art 73); transparency duties (Art 50); duties for general-purpose AI model providers. Per commentary on the Omnibus, Annex III duties apply from 2 December 2027 and Annex I from 2 August 2028; Art 50 has applied since 2 August 2026 | P1 flags (11), P4 (14), HITL assurance and P9 (24), incidents (26), transparency notice (22) |
| **GDPR** | Law | Lawful basis, transparency, minimisation, DPIA for likely high-risk processing (Art 35), data subject rights including erasure, breach notification, limits on solely automated decisions (Art 22) | P2 screen (12), P4 erasure (14), incident clocks (26) |
| **India DPDP Act 2023 and DPDP Rules 2025** | Law | Notice and consent or legitimate use; children and persons with disability (s.9); security safeguards; breach reporting; significant data fiduciary duties; phased commencement (substantive obligations expected around May 2027) | P2 (12), P4 routing flag (14), incident (26) |
| **ISO/IEC 42001:2023** | Certifiable standard | An AI management system: policy, roles, risk and impact assessment, Annex A controls, monitoring, internal audit, management review, continual improvement | The whole lifecycle; operating model (30); P10 (27) |
| **ISO/IEC 42005:2025** | Guidance standard | How to do an AI system impact assessment | P2's "assessments owed" (12) |
| **NIST AI RMF 1.0** (and the SI RMF 2.0 draft) | Voluntary framework | GOVERN, MAP, MEASURE, MANAGE outcomes | Anchors per record (29) |
| **OWASP Top 10s** (LLM 2026, Agentic) | Community guidance | Threat categories | Threat model (20), red team (21) |

Sector rules add to this: financial-services model-risk guidance, medical-device regulation, employment law, and national cyber-incident reporting such as CERT-In directions in India.

### Scope by system, from intake flags

The intake (Chapter 11) asks factual questions and raises **routing flags**: Annex III candidate, people interact with the AI (Art 50), personal data of EU or Indian residents, children or persons with disability, employment decisions. Flags do not decide obligations; they **route questions to counsel**, who classifies the system and records the answer as a P1 record.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx] (in) at (0,0) {P1 intake\\\tiny factual answers};
  \node[bx] (fl) at (3.0,0) {Routing flags\\\tiny Art 50, personal data, ...};
  \node[ok,text width=2.4cm] (rt) at (6.2,0) {Routing table\\\tiny flag $\rightarrow$ instrument};
  \node[dk] (co) at (9.4,0) {Counsel\\\tiny classifies, decides};
  \node[bx,text width=2.4cm] (rec) at (9.4,-1.6) {P1 record + required artefacts};
  \node[hl,text width=2.4cm] (un) at (6.2,-1.6) {Unknown flag:\\\tiny always to counsel};
  \draw[ar] (in) -- (fl); \draw[ar] (fl) -- (rt); \draw[ar] (rt) -- (co); \draw[ar] (co) -- (rec);
  \draw[dar] (rt) -- (un); \draw[dar] (un) -- (co);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: scoping obligations by system. The P1 intake records factual answers, which raise routing flags such as Article 50 or personal data. A routing table maps each flag to an instrument; an unknown flag always goes to counsel. Counsel classifies the system and decides, producing a P1 record and the list of required artefacts.
:::

**Unknown flags go to counsel**, never to "no obligation". The routing table in the companion code enforces it.

### Record once, cite many times

The lifecycle records are designed so that one record evidences several regimes:

| Record | Evidences |
|---|---|
| P4 data inventory | GDPR Art 30 records of processing; DPDP security safeguards; AI Act Art 10 data governance (high-risk); ISO/IEC 42001 Annex A data controls |
| P9 operations plan | AI Act Art 72 post-market monitoring (high-risk); ISO/IEC 42001 clause 9.1; NIST AI RMF MANAGE 4.1 |
| P2 screen | GDPR Art 35 DPIA trigger; ISO/IEC 42005 impact assessment scope |
| HITL reviewer assurance | AI Act Art 14 human oversight (high-risk) |

Cite each with its version (Chapter 29). One honest record beats four documents written for four auditors.

### The regulatory watch-list

Keep a **dated watch-list**: each entry names the instrument, the provision, the date that matters, the **primary source** (EUR-Lex, the Gazette of India, ISO, NIST), the date you checked it, and when to check again. Dates in this field move: the Digital Omnibus changed several AI Act dates after they had been widely quoted. Prefer primary texts over commentary before quoting a client.

::: tryit
List the AI systems you know of in your organisation, including AI features switched on inside vendor products. For each, answer one question: do people interact with it directly, or see content it generated? Every "yes" is an Article 50 flag for counsel.
:::

## Practical demonstration

### Step 1: Route SYS-02's flags

```python
from solutions import ch28
ch28.q1_sys02()
# ['ISO/IEC 42001', 'NIST AI RMF 1.0', 'EU AI Act Art 50', 'GDPR Art 35',
#  'India DPDP Act 2023 + Rules 2025']
ch28.q1_unknown()
# [('UNKNOWN FLAG', "'biometric_in_store' has no route: send to counsel")]
```

### Step 2: One record, many regimes

```python
ch28.q2_one_record_many_regimes("p4.data_inventory")
# ['GDPR Art 30 records of processing', 'DPDP Act security safeguards',
#  'EU AI Act Art 10 data governance (high-risk)', 'ISO/IEC 42001 Annex A data controls']
```

### Step 3: A watch-list entry needs its source

```python
ch28.watch_entry("EU AI Act", "Art 50", "2026-08-02", "", "2026-12-20", "2027-03-20")
# ValueError: watch-list entry missing ['source']
```

### The routing table, annotated

From `code/aidlc/regmap.py`.

```python
ROUTES = {
    "eu_high_risk_candidate": [("EU AI Act Annex III / Art 6",
                                "high-risk classification review by counsel")],          # (1)
    "eu_transparency": [("EU AI Act Art 50", "transparency notice to people interacting with "
                         "or exposed to the AI")],
    "personal_data_eu": [("GDPR Art 35", "DPIA where processing is likely high risk")],
    "personal_data_in": [("India DPDP Act 2023 + Rules 2025",
                          "notice, consent or legitimate use, breach reporting")],
    "children_or_disability_in": [("DPDP Act s.9(1)", "verifiable consent of parent or lawful guardian")],
    "any_ai_system": [("ISO/IEC 42001", "within the AI management system scope: risk and impact assessment"),
                      ("NIST AI RMF 1.0", "map, measure and manage the system's risks")],   # (2)
}

def obligations(flags: set) -> list[tuple]:
    out = list(ROUTES["any_ai_system"])
    for f in sorted(flags):
        if f not in ROUTES:                                                     # (3)
            out.append(("UNKNOWN FLAG", f"'{f}' has no route: send to counsel"))
        elif f != "any_ai_system":
            out += ROUTES[f]
    return out
```

1. Each route names its source, so it can be verified against the current text. The description says what to *confirm*, not what is owed.
2. Every AI system is within the management system and the risk framework, whatever its flags.
3. An unknown flag is never silently dropped; it becomes a question for counsel.

::: troubleshoot
- **A flag you expected produces nothing**: check spelling; misspelled flags appear as `UNKNOWN FLAG`, which is the safe outcome.
- **Counsel disagrees with a route**: update the table through a reviewed change, with the source cited; the table is counsel's configuration, not engineering's.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Asking "are we compliant?" for the organisation | Obligations attach to systems and roles | Map per system from intake flags |
| Engineers deciding legal classifications | Legal risk; inconsistent answers | Flags route questions; counsel decides |
| Treating certification as compliance | Different questions | Law decides obligations; standards show how |
| Quoting dates from commentary | Dates move (the Omnibus) | Primary texts, dated watch-list |
| Writing a separate document per regime | Inconsistent, expensive evidence | Record once, cite many times, with versions |
| Ignoring vendor-embedded AI | Users can be liable too (Clearview) | Third-party AI in the inventory and map |

## Security, privacy and governance

- **Keep a dated regulatory watch-list** with the source of every date; dates in this field move.
- **Prefer primary texts** (EUR-Lex, the Gazette of India, ISO, NIST) over commentary before quoting a client.
- **Data protection law applies now.** GDPR and DPDP obligations do not wait for AI-specific dates.
- **Roles matter.** Under the AI Act, being a provider rather than a deployer changes obligations substantially; fine-tuning or rebranding a model can change your role. Counsel decides.

**Running example.** SYS-02 answers employees' HR questions. Its routing flags are personal data (GDPR and DPDP), Art 50 (people interact with an AI) and, if it ever informs employment decisions, an Annex III candidate review. Counsel's answers become P1 records; the transparency notice becomes a P8 release requirement; the P4 inventory is cited as evidence for GDPR records of processing and DPDP safeguards.

::: foryou
**CISO or DPO:** replace "are we compliant?" with the per-system regulatory map, and own the watch-list with counsel. **Security architect:** make sure each lifecycle record carries the metadata (system, version, date) needed to cite it as evidence. **Engineer:** answer intake questions factually; never guess a legal classification. **Auditor:** check that each obligation on the map points to a dated record and that the watch-list cites primary sources.
:::

## Enterprise use case

**The AI regulatory map (half day).** Take the AI inventory, run the intake flags for each system, and produce one table:

| System | Flags | Obligations to confirm | Evidencing record | Owner | Date checked |
|---|---|---|---|---|---|
| SYS-02 | Art 50; personal data (EU, IN) | Transparency notice; DPIA; DPDP notice | P8 notice; P2 screen; P4 inventory | HR tech / DPO | 2026-12-20 |

Counsel reviews the table, not each system from scratch. Gaps (an obligation with no evidencing record) become the compliance backlog.

## Key takeaways

- Obligations attach to systems and roles; map them per system, from intake flags.
- Flags route questions; counsel decides; unknown flags go to counsel.
- Law decides obligations; standards show how; certification shows an auditor agreed.
- One lifecycle record can evidence several regimes; cite it with the version.
- Keep a dated watch-list from primary sources; dates move.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch28.py`; answers and hints are in Appendix D._

1. **[P, 15 min]** Which of your AI systems would raise the Art 50 flag?
2. **[E, 10 min]** Map one P4 inventory to the obligations it evidences under two regimes.
3. **[C, 5 min]** What is the difference between ISO/IEC 42001 certification and AI Act conformity?
4. **[E, 10 min]** Write a watch-list entry for one regulation, with source and verification date.
5. **[E, 5 min]** Route a flag the table does not know. What happens, and why is that the right behaviour?
6. **[D, 20 min]** Draft the regulatory map row for SYS-06, the SOC copilot. Which questions go to counsel?

## Further reading

_All links checked on 20 December 2026. Always verify against the current official text._

- European Union, *Regulation (EU) 2024/1689 (AI Act)*, consolidated text, and the Digital Omnibus amendments (eur-lex.europa.eu).
- European Union, *Regulation (EU) 2016/679 (GDPR)* (eur-lex.europa.eu).
- Ministry of Electronics and IT, India, *Digital Personal Data Protection Act, 2023* and *DPDP Rules, 2025* (meity.gov.in).
- ISO/IEC 42001:2023 and ISO/IEC 42005:2025 (iso.org).
- NIST, *AI Risk Management Framework* (nist.gov/itl/ai-risk-management-framework).
