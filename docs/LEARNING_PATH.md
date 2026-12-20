# Learning path

The book is written for people who know IT and security well and are new to building AI systems. It follows one order: **understand → build → govern → prove**.

## Suggested schedule (about 45–60 minutes a day)

| Week | Chapters | Goal | You can now… |
|---|---|---|---|
| 1 | 1–3 | Understand how LLMs and agents work, how they are attacked, and the lifecycle | Draw any AI system's context window and say where untrusted text enters |
| 2 | 4–6 | Make real calls safely; build the "LLM proposes, policy disposes" pattern; bound an agent | Explain why a human approval alone is not a control |
| 3 | 7–10 | Agent identity, MCP, permission-aware RAG, multi-agent workflows | Review an agent design for excessive agency and injection paths |
| 4 | 11–15 | Lifecycle phases P1–P5: intake, feasibility, architecture, data, development | Run an intake and grade a team's guardrails |
| 5 | 16–19 | Evaluation, LLM-as-judge, statistics, evidence | Say how many test cases a claim needs, and verify evidence before reading it |
| 6 | 20–23 | Threat modelling, red teaming, release, deployment | Lint a threat model and decide whether a release is allowed |
| 7 | 24–27 | Operations, observability, incidents, continuous improvement | Answer "who finds out tonight?" for any AI system |
| 8 | 28–33 | Regulation, frameworks, governance, evidence supply chain, projects | Produce a regulatory map and a board page; take a system through every phase |

## Reading paths by role

| Role | Start with | Then | Skim |
|---|---|---|---|
| CISO / DPO | 1, 2, 3, 11 | 12, 14, 22, 24, 26, 28, 30 | the code listings |
| Security architect | 1–3, 5–10 | 13, 15, 20–23 | 28–29 |
| Engineer | 1, 4–10 | 15–19, 23, 25, 31 | 28–30 |
| Auditor / GRC | 1–3, 11 | 16, 18–20, 22, 28–31 | 6–10 code |

Every chapter ends with a *What this means for you* box giving the one or two actions for each role.

## Chapter map: text, code, solutions and templates

| Chapter | Text | Code module | Worked solutions | Template |
|---|---|---|---|---|
| **Part I Orientation** | | | | |
| 1. How LLMs and Agents Work | [chapter source](../book/chapters/01-how-llms-work.md) | [`llm_basics`](../code/aidlc/llm_basics.py) | [`ch01.py`](../code/solutions/ch01.py) | — |
| 2. The AI Threat Landscape | [chapter source](../book/chapters/02-threat-landscape.md) | [`threats`](../code/aidlc/threats.py) | [`ch02.py`](../code/solutions/ch02.py) | — |
| 3. The AIDLC and the Lifecycle Spine | [chapter source](../book/chapters/03-aisdlc-overview.md) | [`release`](../code/aidlc/release.py) | [`ch03.py`](../code/solutions/ch03.py) | — |
| **Part II Building Blocks** | | | | |
| 4. Your First Real API Call | [chapter source](../book/chapters/04-first-api-call.md) | [`first_call`](../code/aidlc/first_call.py) | [`ch04.py`](../code/solutions/ch04.py) | — |
| 5. Secure LLM API Foundations | [chapter source](../book/chapters/05-secure-llm-api.md) | [`triage`](../code/aidlc/triage.py), [`audit`](../code/aidlc/audit.py) | [`ch05.py`](../code/solutions/ch05.py) | — |
| 6. The Bounded Agent Loop | [chapter source](../book/chapters/06-agent-loop.md) | [`agent`](../code/aidlc/agent.py) | [`ch06.py`](../code/solutions/ch06.py) | — |
| 7. Agent Identity and Call-Scoped Credentials | [chapter source](../book/chapters/07-agent-identity.md) | [`broker`](../code/aidlc/broker.py) | [`ch07.py`](../code/solutions/ch07.py) | — |
| 8. MCP: Securing the Model Context Protocol | [chapter source](../book/chapters/08-mcp.md) | [`mcp_edge`](../code/aidlc/mcp_edge.py) | [`ch08.py`](../code/solutions/ch08.py) | — |
| 9. Permission-Aware RAG and Poisoned Documents | [chapter source](../book/chapters/09-rag.md) | [`retrieval`](../code/aidlc/retrieval.py) | [`ch09.py`](../code/solutions/ch09.py) | — |
| 10. Multi-Agent Workflows | [chapter source](../book/chapters/10-multi-agent.md) | [`multiagent`](../code/aidlc/multiagent.py) | [`ch10.py`](../code/solutions/ch10.py) | — |
| **Part III The Lifecycle** | | | | |
| 11. Phase 1: Intake and Risk Tiering | [chapter source](../book/chapters/11-p1-intake.md) | [`intake`](../code/aidlc/intake.py) | [`ch11.py`](../code/solutions/ch11.py) | `intake-template.*` |
| 12. Phase 2: Feasibility and the Privacy/AI Impact Screen | [chapter source](../book/chapters/12-p2-feasibility.md) | [`minimise`](../code/aidlc/minimise.py) | [`ch12.py`](../code/solutions/ch12.py) | `p2-feasibility-screen` |
| 13. Phase 3: Architecture and Identity | [chapter source](../book/chapters/13-p3-architecture.md) | [`architecture`](../code/aidlc/architecture.py) | [`ch13.py`](../code/solutions/ch13.py) | `p3-adr-and-identity` |
| 14. Phase 4: Data Inventory and Governance | [chapter source](../book/chapters/14-p4-data.md) | [`retrieval`](../code/aidlc/retrieval.py) | [`ch14.py`](../code/solutions/ch14.py) | `p4-data-inventory` |
| 15. Phase 5: Development, Prompts and Guardrails | [chapter source](../book/chapters/15-p5-development.md) | [`guardrails`](../code/aidlc/guardrails.py) | [`ch15.py`](../code/solutions/ch15.py) | `p5-guardrail-register` |
| 16. Evaluation Foundations | [chapter source](../book/chapters/16-evaluation.md) | [`evals`](../code/aidlc/evals.py) | [`ch16.py`](../code/solutions/ch16.py) | — |
| 17. Hardening LLM-as-Judge | [chapter source](../book/chapters/17-llm-as-judge.md) | [`judge`](../code/aidlc/judge.py) | [`ch17.py`](../code/solutions/ch17.py) | — |
| 18. Statistics for Security Gates | [chapter source](../book/chapters/18-eval-statistics.md) | [`stats`](../code/aidlc/stats.py) | [`ch18.py`](../code/solutions/ch18.py) | — |
| 19. Phase 6: The Test and Evaluation Plan as Code | [chapter source](../book/chapters/19-p6-tep.md) | [`evidence`](../code/aidlc/evidence.py) | [`ch19.py`](../code/solutions/ch19.py) | `p6-test-evaluation-plan` |
| 20. Phase 7: Threat Modelling as Code | [chapter source](../book/chapters/20-p7-threat-model.md) | [`threat_model`](../code/aidlc/threat_model.py) | [`ch20.py`](../code/solutions/ch20.py) | `p7-threat-model` |
| 21. Phase 7: Red Teaming in Practice | [chapter source](../book/chapters/21-red-teaming.md) | [`redteam`](../code/aidlc/redteam.py) | [`ch21.py`](../code/solutions/ch21.py) | — |
| 22. Phase 8: Release Profiles and Readiness | [chapter source](../book/chapters/22-p8-release.md) | [`release`](../code/aidlc/release.py) | [`ch22.py`](../code/solutions/ch22.py) | `p8-release-dossier` |
| 23. Deployment and Infrastructure | [chapter source](../book/chapters/23-deployment.md) | [`deploy`](../code/aidlc/deploy.py) | [`ch23.py`](../code/solutions/ch23.py) | — |
| 24. Phase 9: Operations, Monitoring and Escalation | [chapter source](../book/chapters/24-p9-operations.md) | [`ops`](../code/aidlc/ops.py) | [`ch24.py`](../code/solutions/ch24.py) | `p9-operations-plan` |
| 25. Observability in Practice | [chapter source](../book/chapters/25-observability.md) | [`observability`](../code/aidlc/observability.py) | [`ch25.py`](../code/solutions/ch25.py) | — |
| 26. AI Incident Response | [chapter source](../book/chapters/26-incident-response.md) | [`incident`](../code/aidlc/incident.py) | [`ch26.py`](../code/solutions/ch26.py) | `incident-annex` |
| 27. Phase 10: Continuous Improvement and Lifecycle Governance | [chapter source](../book/chapters/27-p10-improvement.md) | [`improvement`](../code/aidlc/improvement.py) | [`ch27.py`](../code/solutions/ch27.py) | — |
| **Part IV Governance and Leadership** | | | | |
| 28. Regulations and Standards | [chapter source](../book/chapters/28-regulations-standards.md) | [`regmap`](../code/aidlc/regmap.py) | [`ch28.py`](../code/solutions/ch28.py) | — |
| 29. Framework Anchors: NIST AI RMF and the SI RMF 2.0 Draft | [chapter source](../book/chapters/29-framework-anchors.md) | [`anchors`](../code/aidlc/anchors.py) | [`ch29.py`](../code/solutions/ch29.py) | — |
| 30. The AI Governance Operating Model | [chapter source](../book/chapters/30-governance-operating-model.md) | [`governance`](../code/aidlc/governance.py) | [`ch30.py`](../code/solutions/ch30.py) | `governance-raci-inventory` |
| 31. The Supply Chain of Evidence | [chapter source](../book/chapters/31-evidence-supply-chain.md) | [`pins`](../code/aidlc/pins.py), [`testref`](../code/aidlc/testref.py) | [`ch31.py`](../code/solutions/ch31.py) | — |
| **Part V Practice** | | | | |
| 32. Projects: Two Systems Through the Lifecycle | [chapter source](../book/chapters/32-project.md) | [`project`](../code/aidlc/project.py), [`project_hr`](../code/aidlc/project_hr.py) | — | — |
| 33. Upcoming: Live Evidence Against a Real Model | [chapter source](../book/chapters/33-live-evidence.md) | [`live`](../code/aidlc/live.py) | — | — |

## What each part of the repository is for

| Folder | Contents |
|---|---|
| `dist/` | The book as a PDF |
| `book/` | The book's Markdown source, style and build filters |
| `code/aidlc/` | One small, readable module per chapter (standard library only) |
| `code/solutions/` | Worked solutions for every chapter's exercises |
| `code/tests/` | Tests that prove each control works and keep the solutions honest |
| `templates/` | Editable phase records (Markdown and Word) for your own systems |

Questions answered by labels in each chapter: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment.
