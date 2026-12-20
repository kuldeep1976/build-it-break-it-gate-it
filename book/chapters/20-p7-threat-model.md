# Phase 7: Threat Modelling as Code

**Learning objective.** Write an AI threat model that a linter can check: harms first, flows classified by trust, threats that cite tests, coverage of the OWASP agentic list, and a computed readiness status.

## Why this matters

A threat model in a slide deck says "mitigated". A threat model as code has to show the test that proves it. Over this journey the agentic threat model went through six versions, and each version was driven by a test that failed.

## Core concepts

**Harms first.** Start from what must never happen ("an exploitable vulnerability on a critical asset is filed below its floor"), with severity. Then flows (who sends what to where, and whether it is trusted), then threats, controls and tests.

**Linter rules (abridged).**

| Rule | Checks |
|---|---|
| R1 | Every Critical/High harm is reached by a live threat |
| R2 | Every untrusted flow into a consequential sink is covered |
| R3 | `mitigated` cites at least one test, and the test exists |
| R5 | No risk acceptance on a Critical harm |
| R6 | Critical blockers = open or partial threats on a Critical harm |
| R7 | A named reviewer who is not the owner |
| R8 | Every ID in the declared baseline is covered, or N/A with a reason and a re-model trigger |
| R12 | Re-model triggers are machine-readable; a fired trigger needs a recorded reassessment |
| R13 | Tests in another part of the repository are verified to exist (and, in the build, to pass) |

**Baselines.** For agents: OWASP Top 10 for Agentic Applications (ASI01–ASI10). For LLM applications: the OWASP LLM Top 10 2026, where LLM03 is Excessive Agency and LLM04 is Supply Chain. An earlier version of this framework required LLM03 believing it was supply chain, and the linter passed every model for weeks. Pin IDs in code, verify them against the source, and print the titles.

**Residuals as passing tests.** A known residual risk (for example "both feeds spoofed") is kept as a test that demonstrates the attack, so any claim to have fixed it must change a test.

**Input integrity.** For every deterministic control, list its inputs and give each one an integrity control. A floor is only as trustworthy as its inputs. A single-source fact (for example EPSS) may raise a floor but never lower it, and a missing value is the worst case.

## Practical demonstration

```python
# LINT_ERROR | NOT_READY (blockers or no reviewer) | READY
threat_model.check(tm, existing_tests)
```

## Security, privacy and governance

- Control IDs need a registry. Two labs once used one ID for two different controls.
- The independent reviewer is a control in its own right. Without one, every "mitigated" is author-assessed.

**Running example.** SYS-01A's model maps all ten ASI categories. ASI05 (code execution) is N/A with the trigger key `exec`; when an MCP server was adopted, the `mcp` key fired and the linter required a recorded reassessment before the model could lint clean.

## Enterprise use case

Ask for the client's AI threat model and run three checks: does each Critical harm have a threat, does each "mitigated" cite a test you can run, and are the OWASP IDs from the current edition?

## Key takeaways

- Mitigated means "a test shows it", nothing less.
- N/A needs a reason and a trigger that a machine can check.
- Every input to a safety control needs its own integrity control.

## Practical questions

1. Write three harms for an HR RAG assistant, with severities. Which flows reach them?
2. Mark one ASI category N/A for a system you know. Write the reason and a machine-checkable trigger.
3. Give an example where "two tools agree" is still one witness.
4. Why must the reviewer be someone other than the owner, even if the owner is the most knowledgeable person?
