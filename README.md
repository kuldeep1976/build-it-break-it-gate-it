<p align="center"><img src="docs/cover.png" alt="Practical AIDLC cover" width="360"></p>

# Practical AIDLC

**Building Secure, Evidence-Driven AI Systems Across the Software Lifecycle**

An open book and companion code for security leaders and engineers who need to build, govern and approve AI systems
(LLM applications, agents, MCP servers and RAG assistants) with evidence that code can check.

- 📘 **Book (PDF):** [`dist/practical-aidlc.pdf`](dist/practical-aidlc.pdf), 21 chapters + appendices; every chapter ends with practical questions
- 🧪 **Code:** [`code/`](code), one runnable module per chapter (`code/aidlc/`), 34 tests, Python 3.11+, no network or API key needed
- 🛠 **Project chapter:** `python -m aidlc.project` takes one synthetic system through every lifecycle phase

## Contents

| Part | Chapters |
|---|---|
| I Foundations | 1 Secure LLM API foundations · 2 Evaluation · 3 Hardening LLM-as-judge · 4 Statistics for security gates |
| II The Lifecycle | 5 AI SDLC and the spine · 6 P1 Intake and risk tiering · 7 P2 Feasibility and privacy screen · 8 P3 Architecture and identity · 9 P4 Data governance · 10 P6 Test and evaluation plan · 11 P7 Threat modelling as code · 12 P8 Release · 13 P9 Operations |
| III Agents, MCP and RAG | 14 The bounded agent loop · 15 Agent identity and call-scoped credentials · 16 MCP · 17 Permission-aware RAG |
| IV Governance and Evidence | 18 Framework anchors (NIST AI RMF / SI RMF 2.0 draft) · 19 The supply chain of evidence |
| V Practice | 20 **Project:** SYS-01A through the lifecycle · 21 **Upcoming:** live evidence against a real model |

## Quick start

```bash
cd code
python -m venv .venv && . .venv/bin/activate
pip install pytest
python -m pytest -q          # 34 passed
python -m aidlc.project      # the project chapter, end to end
```

Rebuild the PDF (needs pandoc 3 and XeLaTeX with TikZ/tcolorbox): `make pdf`. The design lives in `book/style.tex`,
`book/frontmatter.tex` (cover, title and copyright pages), `book/backcover.tex` and `book/filters/boxes.lua`; the fonts
are bundled in `book/fonts/` so the build is identical everywhere.

## Principles

1. **The model proposes; code disposes.** No safety outcome depends on model compliance.
2. **Unknown means worst.** Missing inputs, labels, answers and tests fail to their safe value.
3. **A claim is not evidence.** Controls count when a test shows what they catch, bound to what ships.

## Scope and honesty

All data is synthetic (`CVE-2099-*`, `AST-*`, fictional organisations), and all models in the examples are scripted.
The control logic assumes a worst-case model and does not depend on model behaviour; the numbers do, and must be
re-measured on your systems. Chapter 21 describes the live-model runs that come next. Verify framework and regulatory
references against current versions before relying on them.

## License

Book text, cover artwork, figures and code: [Apache License 2.0](LICENSE). See [NOTICE](NOTICE).
Bundled fonts keep their own licences (SIL OFL 1.1 for Crimson Text and Fira Sans; DejaVu licence): see `book/fonts/`.
