# Phase 2: Feasibility and the Privacy/AI Impact Screen

**Learning objective.** Screen each system version and each data element before build, decide what full assessments are owed, and back every minimisation claim with an enforcing control and evaluation evidence.

## Why this matters

Privacy reviews often stop at "we will minimise data". In the lab, the version-1 screen said "drop image names and paths, not needed", and that halved P1 recall on the mock model. Minimisation that removes decision-relevant facts is a safety regression.

## Core concepts

**A per-element screen.** For each data element: classification, treatment (`clear`, `drop`, `derived`, `count-only`), purpose justification, retention, and where it goes. Blocking rules include secrets leaving the boundary (secrets may leave only as counts), unknown provider training terms (treated as "trains on inputs"), and missing retention terms.

**Derive, don't drop.** Replace a confidential identifier with a derived label from a local register. For example, a hostname becomes `asset_tier: critical`. Rules: a declared local source, at most eight low-classification labels, and a fail-closed default equal to the riskiest label.

**Minimisation of a decision field needs evaluation evidence.** Compare modes (raw, drop, derive) on the golden set with a paired test. A regression blocks P2.

**Assessments owed, not performed.** The screen says *which* full assessments are required (an AI impact assessment at T2 and above, using ISO/IEC 42005; a DPIA when two or more EDPB criteria apply to personal data; DPDP obligations for significant data fiduciaries). It does not pretend to be them.

**Runtime enforcement.** An allow-list of outbound fields plus a tripwire over the final payload (credential shapes, internal hostnames, client identifiers). Any hit fails closed: nothing leaves.

## Practical demonstration

```python
p = minimise.derive({"cve_id": ..., "cvss": 9.8, "asset_id": "AST-999"}, register={})
# unregistered asset -> asset_tier "critical"
# raises Blocked
minimise.outbound({**p, "description": "see pay-core-01.corp.internal"})
```

## Security, privacy and governance

- An unverified "no training on inputs" answer is treated as "may train". Ask for the contract clause.
- Feasibility includes cost. A system that is secure but costs more than its budget is not feasible.

**Running example.** For SYS-01A, the hostname field is replaced by `asset_tier` derived from the register. The drop-versus-derive comparison on the golden set shows that dropping the field loses P1 recall while deriving does not, so derive is the approved treatment.

## Enterprise use case

For a SOC copilot, list every field sent to the model provider. For each, ask: needed for the decision? Can it be derived? What does the tripwire do if it appears anyway?

## Key takeaways

- Screen versions and elements, not projects.
- Derive labels instead of dropping facts, and prove it with an evaluation.
- A screen without an enforcing control is a claim.

## Practical questions

1. Choose three fields from a real prompt you have seen. Classify each and pick a treatment. Which ones are needed for the decision?
2. Design the derived-label set for "user identity" in an HR assistant. What is the fail-closed default?
3. Write two tripwire patterns for your organisation's identifiers. What false positives do you expect?
4. Why does dropping a field require evaluation evidence, when adding a field does not?
