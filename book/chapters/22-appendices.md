\appendix

# Templates and Consulting Formats

The framework templates developed alongside these chapters, and the short engagement formats derived from them.

| Template | Phase | Chapter |
|---|---|---|
| AI Use-Case Intake and Risk Tier | P1 | 6 |
| Feasibility and Privacy / AI Impact Screen | P2 | 7 |
| Architecture and Identity Design Record | P3 | 8 |
| Data Inventory and Governance Record | P4 | 9 |
| Agent Tool Risk Checklist; HITL Reviewer Assurance | P5 | 13–14 |
| Test and Evaluation Plan | P6 | 10 |
| AI System Threat Model; Guardrail Register | P7 | 11 |
| Release Profile and Readiness Dossier | P8 | 12 |
| Operations, Monitoring and Escalation Plan | P9 | 13 |

| Consulting format | Length | Chapter |
|---|---|---|
| Portfolio intake workshop | 90 min | 6 |
| Architecture and identity review | 60 min | 8 |
| "Where are all the copies?" | 45 min | 9 |
| "Show me your AI repo" / evidence assembly | 30 min | 10, 19 |
| "Which inputs can make your AI do less?" | 30 min | 11 |
| "Show me why this is allowed to be in production" | 45 min | 12 |
| "Who finds out tonight?" | 45 min | 13 |
| "Prove your human in the loop works" | 60 min | 13 |
| "Show me where your agent's credentials come from" | 20 min | 15 |
| MCP server acceptance test | 45 min | 16 |
| "Is your AI governance citing the framework you think it is?" | 30 min | 18 |

# Glossary

- **ADR.** Architecture decision record.
- **Attestation.** A signed statement binding evidence to its subject (bytes, plan, commit, run).
- **Canary.** A known-answer item used to measure whether a reviewer or judge catches what it should.
- **Clopper–Pearson.** An exact binomial confidence interval.
- **Completeness invariant.** Every declared input ends as an output or an escalation.
- **Fact ledger.** Facts recorded only from executed tool results, with provenance.
- **Fail closed.** On error, take the safe outcome. Never "fail silent": someone must find out.
- **Floor.** A deterministic minimum computed from facts.
- **MCP.** Model Context Protocol.
- **Mutation testing.** Deliberately breaking code to confirm that the tests notice.
- **Rule of Two.** An agent should not combine untrusted input, sensitive data and external communication.
- **Spine.** The machine-readable list of lifecycle artefacts by tier.
- **Tier (T1–T3).** Advisory; acts with approval; autonomous or outcome-determining.
- **TOFU.** Trust on first use: an explicit, reviewable decision to accept and pin an unpinned source.

# Running the Companion Code

```
git clone <your fork of practical-aidlc>
cd practical-aidlc/code
python -m venv .venv && . .venv/bin/activate
pip install pytest            # scipy optional, used by one cross-check
python -m pytest -q
python -m aidlc.project
```

Requirements: Python 3.11 or newer. No network access or API key is needed, except for Chapter 21's live harness, which refuses to run without both.

To rebuild this PDF: `make pdf` at the repository root (needs pandoc and XeLaTeX).
