# AIDLC skills: overview

*Build It, Break It, Gate It* teaches a ten-phase lifecycle for secure AI development (the AIDLC), where every
phase leaves a record that code can check. The six skills in [`skills/`](../skills) package the most-used of those
checks so that Claude can apply them to your own systems: you describe an agent, a guardrail list, an evaluation
or a governance set-up, and the skill walks through the book's workflow, runs the checks and explains what is
missing.

You can also use every skill **without Claude**: each one ships a small command-line tool and worked examples.

## The six skills at a glance

| Skill | Ask it when you want to… | Phase | Chapters | Main output |
|---|---|---|---|---|
| [Architecture and identity review](aidlc-architecture-identity-review.md) | review an agent or MCP design for least privilege, identity and the Rule of Two | P3 | 7, 8, 10, 13 | Findings AR2–AR7, ADR gaps, MCP admission record |
| [Guardrail register](aidlc-guardrail-register.md) | find out which "guardrails" are real controls | P5 | 5, 15 | Each guardrail graded NOT_A_CONTROL / CONDITIONAL / RELIED_ON |
| [Evaluation gate](aidlc-evaluation-gate.md) | decide whether test results justify a release | P6 | 16–19 | PASS / INSUFFICIENT_EVIDENCE with a lower bound |
| [Threat model lint](aidlc-threat-model-lint.md) | check that a threat model is complete and honest | P7 | 2, 20, 21 | LINT_ERROR / NOT_READY / READY |
| [Regulatory and framework map](aidlc-regulatory-framework-map.md) | list which laws and frameworks apply, and check citations | Gov. | 28, 29 | Obligations to confirm with counsel, anchor-lint findings |
| [Governance operating model](aidlc-governance-operating-model.md) | set up RACI, inventory, change control and drift checks | P10 | 27, 30, 31 | RACI, inventory and change findings; drift level |

## Where the skills sit in the lifecycle

```
P1 Intake ─ P2 Feasibility ─ P3 Architecture ─ P4 Data ─ P5 Development ─ P6 Evaluation ─ P7 Threat model ─ P8 Release ─ P9 Operations ─ P10 Improvement
                                   │                            │                 │                 │                                                    │
                     architecture-identity-review     guardrail-register   evaluation-gate   threat-model-lint                          governance-operating-model

regulatory-framework-map: applies across all phases (one map per system)
```

A typical order for one system is: architecture review → guardrail register → threat model lint → evaluation gate,
with the regulatory map started at intake and the governance skill run across the whole portfolio.

## How the skills fit together

- **Threat model ↔ guardrails.** A Critical harm can be marked *mitigated* in the threat model only if the guardrail
  register has a `RELIED_ON` control for it, backed by a passing test.
- **Threat model ↔ evaluation.** Threats become golden-set cases; the evaluation gate decides whether the tests
  that prove a mitigation are strong enough to count.
- **Architecture ↔ threat model.** A broken Rule of Two (AR7) is a flow from untrusted text to an external action:
  it must appear in the threat model.
- **Governance ↔ everything.** The `change` check says which records (threat model, evaluation plan, release
  profile and so on) a change invalidates, so the other skills are re-run.

## Principles every skill follows

1. **Unknown means worst.** A missing tier, label, approval or answer is scored as the riskiest value.
2. **The model proposes, code disposes.** No control may depend on the model behaving well.
3. **A claim is not evidence.** A control counts when a test shows what it catches, bound to the version that ships.
4. **Synthetic data in examples.** Real client data goes into a check only with permission, never into examples.

The checks are deterministic: they decide whether a record is *complete, bound and consistent*. Whether a design is
*right* is still a decision for the people named in the record.

## Next steps

- [Installing and using the skills](Installing-and-using-the-skills.md)
- [Skills folder README](../skills/README.md)
- [The book (PDF)](../dist/build-it-break-it-gate-it.pdf) and the [learning path](../docs/LEARNING_PATH.md)
