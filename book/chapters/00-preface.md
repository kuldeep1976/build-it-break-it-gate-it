# Preface {.unnumbered}

This is a practical guide to building AI systems that you can defend in front of an auditor, a board and an attacker. Its method is in the title:

- **Build it.** Every chapter turns one idea into runnable code.
- **Break it.** Every control is attacked, usually with a model that obeys every injected instruction, before it is allowed to count.
- **Gate it.** Every lifecycle phase produces a record that code can check, and release is a computed decision over those records.

**Who it is for.** Readers with IT or cybersecurity experience who are new to AI engineering: CISOs and DPOs who must govern AI adoption, security architects who must approve agents, RAG assistants and MCP servers, and engineers who must build them so they can be approved. No prior machine-learning knowledge is assumed. Part I starts from how a language model works.

**How the book is organised.**

| Part | Chapters | What you learn |
|---|---|---|
| I Orientation | 1–3 | How LLMs and agents work, how they are attacked, and the shape of the AI development lifecycle (AIDLC) |
| II Building Blocks | 4–10 | A real API call, secure LLM patterns, agents, identity, MCP, RAG and multi-agent workflows |
| III The Lifecycle, Phase by Phase | 11–27 | P1 intake to P10 continuous improvement, including evaluation, red teaming, deployment, observability and incident response |
| IV Governance and Leadership | 28–31 | Regulations and standards, framework anchors, the operating model, and the supply chain of evidence |
| V Practice | 32–33 | Two end-to-end projects, and the next step: live evidence |

**Reading paths.**

| You are | Read first | Then | Skim |
|---|---|---|---|
| New to the field | 1–3, 4–6 | 9, 11–14, 16, 20 | 18, 31 |
| CISO, DPO or risk leader | 1–3, 11, 20 | 22, 24, 26, 28–30 | 4, 8, 23 |
| Security architect | 2, 3, 6–10 | 13, 14, 20–23 | 16–18 |
| AI or software engineer | 1, 4–10 | 15–19, 23, 25 | 28–30 |
| Auditor or assessor | 3, 11, 19 | 20, 22, 29–31 | 4–10 |

**How each chapter works.** Each chapter opens with an *In this chapter* roadmap (level, time, prerequisites), a *Key terms* box and, where one exists, an *In the real world* case with its sources. Concepts are explained from first principles, with diagrams and *Try it* steps along the way. A hands-on section walks through the companion code, with full annotated listings, an optional *With a real model* sidebar and a *Troubleshooting* box. The chapter then covers common mistakes, security and governance, a *Running example*, *What this means for you* by role, an enterprise use case, *Key takeaways* and graded *Practical questions*, with worked solutions in `code/solutions/` and answers in Appendix D. Editable templates are in `templates/`. Every chapter in this edition follows this format; Chapter 33 is marked as upcoming because its live results have not yet been produced, and Chapters 19, 25, 32 and 33 have no *In the real world* case because no fitting, verifiable public case exists.

**Three running examples** recur throughout (Chapter 3 introduces them): **SYS-01A**, a vulnerability-triage agent; **SYS-02**, an HR policy assistant built on RAG; and **SYS-06**, a SOC copilot that recommends closures and host isolation.

**Three rules hold throughout.**

1. *The model proposes; code disposes.* No safety outcome depends on the model complying.
2. *Unknown means worst.* Every missing input, label, answer or test fails to its safe value.
3. *A claim is not evidence.* A control counts only when a test shows what it catches, and the evidence is bound to what ships.

**What the book does not claim.** Every example runs on synthetic data (`CVE-2099-*` vulnerabilities, `AST-*` assets, fictional organisations), and almost all of them use scripted models. The *control logic* is model-independent, because it is tested against the worst-case model. The *numbers* are properties of the synthetic data: re-measure them on your own systems. Chapter 33 is the plan for doing that with a live model. Regulatory and framework references were checked against the sources named in the text in December 2026. Verify current versions before relying on them. Nothing here is legal advice.

**Companion code.** Everything is at **https://github.com/kuldeep1976/build-it-break-it-gate-it/**: every chapter has a runnable module in `code/aidlc/`, tests in `code/tests/` and worked solutions in `code/solutions/`, and editable templates are in `templates/`. Set-up is in Appendix A; corrections and questions are welcome as issues in that repository.

The book and the code are licensed under the Apache License 2.0.
