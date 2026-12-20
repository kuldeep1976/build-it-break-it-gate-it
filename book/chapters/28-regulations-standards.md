\part{Governance and Leadership}

# Regulations and Standards

**Learning objective.** Know which regulations and standards shape an AI programme, what each one asks of you in practice, and how the lifecycle records in this book provide the evidence.

## Why this matters

Security leaders are asked "are we compliant with the AI Act?" before anyone has an inventory. The useful answer is a map: which systems are in scope of which rule, which lifecycle record evidences which obligation, and which questions belong to counsel. This chapter is orientation, not legal advice. Every date and article below was checked against the sources named in the project notes in December 2026 and must be verified against the current official text.

## Core concepts

**The landscape (as checked December 2026).**

| Instrument | Type | What it asks for, in practice | Evidence in this book |
|---|---|---|---|
| EU AI Act (Regulation (EU) 2024/1689, amended by the Digital Omnibus) | Law | Prohibited practices; risk-based duties for high-risk systems (Annex I/III), including risk management, data governance, logging, human oversight (Art 14), post-market monitoring (Art 72); transparency (Art 50). Per commentary on the Omnibus, Annex III duties apply from 2 Dec 2027 and Annex I from 2 Aug 2028; Art 50 has applied since 2 Aug 2026 | P1 flags (11), P4 (14), HITL assurance (24), P9 (24), transparency notice (22) |
| GDPR | Law | Lawful basis, minimisation, DPIA for high-risk processing (Art 35), rights including erasure, breach notification | P2 screen (12), P4 erasure (14), incident clocks (26) |
| India DPDP Act 2023 and Rules 2025 | Law | Notice and consent or legitimate use, children and persons with disability (s.9), security safeguards, breach reporting, significant data fiduciary duties; phased dates (substantive obligations expected around May 2027) | P2 (12), P4 routing flag (14), incident (26) |
| ISO/IEC 42001:2023 | Certifiable management-system standard | An AI management system: policy, roles, risk and impact assessment, Annex A controls, monitoring, internal audit, management review, continual improvement | The whole lifecycle, the operating model (30), P10 (27) |
| ISO/IEC 42005:2025 | Guidance standard | How to do an AI system impact assessment | P2's "assessments owed" (12) |
| NIST AI RMF 1.0 (and the SI RMF 2.0 draft) | Voluntary framework | Govern, Map, Measure, Manage outcomes | Anchors per record (29) |
| OWASP Top 10s (LLM 2026, Agentic) | Community guidance | Threat categories | Threat model coverage (20), red team (21) |

**How to use the map.**

1. **Scope by system, not by organisation.** The intake (Chapter 11) raises routing flags (Annex III candidate, Art 50, personal data, children). Counsel classifies.
2. **Record once, cite many times.** One P4 inventory evidences GDPR records, DPDP safeguards, AI Act data governance and ISO 42001 controls. Cite each with its version (Chapter 29).
3. **Separate law from standard.** Law decides obligations. Standards show *how* you meet them, and certification shows that an auditor agreed.

**Unknown flags go to counsel.** The routing table in the companion code sends any flag it does not recognise to counsel, never to "no obligation".

## Practical demonstration

```python
regmap.obligations({"eu_transparency", "personal_data_in"})
# ISO/IEC 42001 ..., NIST AI RMF 1.0 ..., EU AI Act Art 50 ..., India DPDP Act 2023 + Rules 2025 ...
regmap.obligations({"made_up"})   # ... ('UNKNOWN FLAG', "'made_up' has no route: send to counsel")
```

## Security, privacy and governance

- Keep a dated "regulatory watch-list" with the source of every date. Dates in this field move (the Omnibus changed several).
- Prefer primary texts (EUR-Lex, the Gazette of India, ISO, NIST) over commentary before quoting a client.

**Running example.** SYS-02 answers employees' HR questions. Its routing flags are personal data (GDPR and DPDP), Art 50 (people interact with an AI) and, if it ever informs employment decisions, an Annex III candidate review. Counsel's answers become P1 records; the transparency notice becomes a P8 release requirement.

## Enterprise use case

**AI regulatory map (half day).** Take the AI inventory, run the intake flags for each system, and produce one table: system, flags, obligations to confirm, evidencing record, owner, date.

## Key takeaways

- Map obligations per system, from intake flags, with counsel deciding.
- One lifecycle record can evidence several regimes. Cite it with the version.
- Verify every date against the primary text.

## Practical questions

1. Which of your AI systems would raise the Art 50 flag?
2. Map one P4 inventory to the obligations it evidences under two regimes.
3. What is the difference between ISO/IEC 42001 certification and AI Act conformity?
4. Write a watch-list entry for one regulation, with source and verification date.
