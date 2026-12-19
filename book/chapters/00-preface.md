# Preface {.unnumbered}

This book records a working journey: building an end-to-end AI software development lifecycle (AIDLC) that a security leader can defend in front of an auditor, a board and an attacker. It was written one session at a time. Each chapter introduced one idea, built it as code, tested it, and attacked it before it was allowed to count.

**Who it is for.** Readers with solid IT and cybersecurity experience who want hands-on depth in modern AI engineering: CISOs and DPOs who must govern AI adoption, security architects who must approve agents, RAG assistants and MCP servers, and engineers who must build them so that they can be approved.

**How it is organised.**

- **Part I, Foundations (Chapters 1–4):** the smallest secure LLM application and the evaluation discipline everything else depends on.
- **Part II, The Lifecycle (Chapters 5–13):** the AI SDLC phase by phase. Each phase produces a checkable record that a release gate composes.
- **Part III, Agents, MCP and RAG (Chapters 14–17):** the systems that act and retrieve.
- **Part IV, Governance and Evidence (Chapters 18–19):** framework anchors and the supply chain of evidence itself.
- **Chapter 20** is a project chapter that takes one system through every phase.
- **Chapter 21** is the upcoming chapter: running the framework against a live model.

**Three rules hold throughout.**

1. *The model proposes; code disposes.* No safety outcome depends on the model complying.
2. *Unknown means worst.* Every missing input, label, answer or test fails to its safe value.
3. *A claim is not evidence.* A control counts only when a test shows what it catches and the evidence is bound to what ships.

**What the book does not claim.** Every example runs on synthetic data (`CVE-2099-*` vulnerabilities, `AST-*` assets, fictional organisations) with scripted mock models. The *control logic* is model-independent: the attacks assume a model that obeys every injected instruction, which is the worst case. The *numbers* in the examples are properties of the synthetic data and must be re-measured on your own systems. Regulatory and framework citations were checked against the sources named at the time of writing. Verify the current versions before you rely on them.

**Companion code.** Every chapter has a runnable module in `code/aidlc/` and tests in `code/tests/`:

```
cd code && pip install pytest && python -m pytest -q
python -m aidlc.project            # Chapter 20, end to end
```

The book and the code are licensed under the Apache License 2.0.
