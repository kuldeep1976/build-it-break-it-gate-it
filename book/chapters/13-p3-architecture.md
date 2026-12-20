# Phase 3: Architecture and Identity

**Learning objective.** Produce architecture decision records and identity records that code can check for existence, completeness, independent approval and agreement with what ships.

## Why this matters

Architecture reviews usually check that a diagram exists. The failures that matter are in the details: a write tool behind a `:read` scope, agents sharing one service credential, grants broader than the tools need, an MCP server admitted without testing.

## Core concepts

**ADRs per category, by tier.** T1: model provider, hosting and data residency. T2 adds orchestration, tool integration, identity and credentials. T3 adds human oversight. Each ADR has at least two options, four mandatory criteria (security, cost, data residency, exit), an exit plan, and approval by a named person who is not the owner.

**Identity rules.**

| Rule | Check |
|---|---|
| Scope laundering | No write or external tool sits behind a `:read` scope |
| Least privilege, both ways | Grants equal exactly the scopes the agent's tools need |
| Platform-issued identity | One workload identity per agent (IRSA, SPIFFE, cloud workload identity, Vault). Grants held in a repository are not an identity |
| Call-scoped writes | Write credentials are minted per call at T2, and for every call at T3 (Chapter 7) |
| Rule of Two, computed | From the tools an agent holds, not from a declaration |

**MCP admission.** For each MCP server: evidence for each admission question, six acceptance attacks (Chapter 8), and two critical ones. Are unknown arguments rejected or ignored? Is authorisation re-checked where the tool runs? Admission evidence is only as strong as its weakest test.

**Capabilities of record only rise.** If P3 shows an MCP server that P1 never declared, the intake was understated and P1 reopens.

**What P3 approves is what P8 pins.** The grants digest and tool-list digests in the release profile must equal the P3 records.

## Practical demonstration

```python
architecture.check(plan)
# AR2 scope laundering        AR3 identity not platform-issued
# AR4 grants != tool scopes    AR7 Rule of Two broken
```

## Security, privacy and governance

- A shared credential across agents is the most common finding in client environments. One identity per agent is the remediation pattern.
- ISO/IEC 42001 Annex A and NIST AI RMF MAP 4.1 (components, including tools) are natural anchors. Cite them with the version (Chapter 29).

**Running example.** SYS-02's first design used one service account (`hcm-svc`) for retrieval and case creation. The P3 check reports shared identity and an over-broad grant; the approved design splits it into `hr-reader-01` (read) and `hr-case-01` (create case with approval).

## Enterprise use case

**Architecture and identity review (60 minutes).** Collect the trust-boundary diagram, one ADR per required category, the agent table from the real IAM/OAuth export, and a live demonstration of each MCP server refusing a token for another resource and an undeclared argument.

## Key takeaways

- Code checks that a design decision exists, is complete, was independently approved and is the one that shipped. People judge whether it was right.
- Identity is platform-issued, per agent, least privilege both ways.

## Practical questions

1. Find a tool in a system you know whose scope name understates what it does. What would you rename it to?
2. Write an ADR for "tool integration" with two options and an exit plan. What makes the exit plan credible?
3. Why are both over-grant and under-grant release blockers?
4. An agent reads web content, reads the CRM and can send email. Propose a split into two agents and say what crosses the boundary between them.
