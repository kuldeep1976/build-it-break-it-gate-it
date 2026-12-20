<p align="center"><img src="docs/cover.png" alt="Build It, Break It, Gate It: book cover" width="360"></p>

# Build It, Break It, Gate It

**A Practical Guide to Secure AI Development**

An open book and companion code for security leaders, architects and engineers who are new to AI engineering and need
to build, govern and approve AI systems (LLM applications, agents, MCP servers, RAG assistants) with evidence that
code can check.

- 📘 **Book (PDF):** [`dist/build-it-break-it-gate-it.pdf`](dist/build-it-break-it-gate-it.pdf): 33 chapters in five parts, plus appendices
- 🧪 **Code:** [`code/`](code): one runnable module per chapter, worked solutions in `code/solutions/`, 82 tests, Python 3.11+, no network or API key needed
- 🛠 **Projects:** `python -m aidlc.project` (triage agent) and `python -m aidlc.project_hr` (HR RAG assistant)
- 🗂 **Templates:** [`templates/`](templates): editable Markdown and Word versions of every phase record
- 🤖 **Claude skills:** [`skills/`](skills): six AIDLC skills (architecture and identity, guardrails, evaluation, threat model, regulatory map, governance) that run the book's checks on your own systems; see the [skills wiki](wiki/Home.md)
- ✅ Graded practical questions in every chapter, real-world cases with sources, with **answers and hints** (Appendix D), **chapter checklists** (Appendix C) and **reading paths by role** (Preface)

## Start here

1. **[Getting started](docs/GETTING_STARTED.md)**: install, run the tests and do your first exercise in about 15 minutes.
2. **[Learning path](docs/LEARNING_PATH.md)**: an eight-week plan, reading paths by role, and a map from every chapter to its code, solutions and templates.
3. **[The book (PDF)](dist/build-it-break-it-gate-it.pdf)**: read alongside the code.
4. **[Skills wiki](wiki/Home.md)**: use the book's checks through Claude, or from the command line.
5. Stuck or found a mistake? Open an issue ([contributing guide](CONTRIBUTING.md)).

## Contents

| Part | Chapters |
|---|---|
| **I Orientation** | 1 How LLMs and agents work · 2 The AI threat landscape · 3 The AIDLC and the lifecycle spine |
| **II Building Blocks** | 4 Your first real API call · 5 Secure LLM API foundations · 6 The bounded agent loop · 7 Agent identity and call-scoped credentials · 8 MCP · 9 Permission-aware RAG · 10 Multi-agent workflows |
| **III The Lifecycle, Phase by Phase** | 11 P1 Intake and risk tiering · 12 P2 Feasibility and privacy screen · 13 P3 Architecture and identity · 14 P4 Data governance · 15 P5 Development, prompts and guardrails · 16 Evaluation foundations · 17 LLM-as-judge · 18 Statistics for security gates · 19 P6 Test and evaluation plan · 20 P7 Threat modelling as code · 21 P7 Red teaming in practice · 22 P8 Release · 23 Deployment and infrastructure · 24 P9 Operations · 25 Observability · 26 AI incident response · 27 P10 Continuous improvement |
| **IV Governance and Leadership** | 28 Regulations and standards · 29 Framework anchors (NIST AI RMF / SI RMF 2.0 draft) · 30 The AI governance operating model · 31 The supply chain of evidence |
| **V Practice** | 32 Projects: two systems through the lifecycle · 33 Upcoming: live evidence against a real model |
| **Appendices** | A Lab set-up · B Templates and consulting formats · C Chapter checklists · D Answers and hints · E Glossary |

Three running examples appear throughout: **SYS-01A** (vulnerability-triage agent), **SYS-02** (HR policy assistant
built on RAG) and **SYS-06** (SOC copilot).

## Quick start

```bash
git clone https://github.com/kuldeep1976/build-it-break-it-gate-it.git
cd build-it-break-it-gate-it/code
python -m venv .venv && . .venv/bin/activate
pip install pytest
python -m pytest -q             # 82 passed
python -m aidlc.project         # project A
python -m aidlc.project_hr      # project B
```

Rebuild the PDF (pandoc 3 and XeLaTeX with TikZ/tcolorbox): `make pdf`. The design lives in `book/style.tex`,
`book/frontmatter.tex`, `book/backcover.tex` and `book/filters/boxes.lua`; the fonts are bundled in `book/fonts/`.

## Principles

1. **The model proposes; code disposes.** No safety outcome depends on the model complying.
2. **Unknown means worst.** Missing inputs, labels, answers and tests fail to their safe value.
3. **A claim is not evidence.** A control counts when a test shows what it catches, bound to what ships.

## About the author and how this book was made

Written by **Kuldeep Tomar** ([LinkedIn](https://www.linkedin.com/in/kuldeep-t-5b21316)). This book was written
with substantial help from generative AI tools under the author's direction. AI-assisted work can contain
mistakes: verify facts, dates and legal references against primary sources before relying on them. Recommendations
and corrections are welcome through LinkedIn or a [repository issue](https://github.com/kuldeep1976/build-it-break-it-gate-it/issues), and will be credited.

## Trademarks and third-party material

Product, company and service names are trademarks of their respective owners, used only for identification and for
reporting and commentary on public events; no affiliation or endorsement is implied, and the book is vendor neutral.
Real-world cases are summaries of the public sources cited with each case, with short attributed quotations.
Standards, frameworks and regulations are referenced, not reproduced. The Apache License covers only the original
text, figures and code here, not third-party works or the bundled fonts. If you believe any content infringes your
rights, please open an issue or contact the author, and it will be reviewed promptly.

## Scope and honesty

All data is synthetic (`CVE-2099-*`, `AST-*`, fictional organisations), and examples use scripted models, except
the real-call chapters, which refuse to run without a key and a pinned model. The control logic is tested against a
worst-case model; the numbers must be re-measured on your own systems. Regulatory and framework references were
checked in December 2026 against the sources named in the text: verify them before relying on them. Nothing here is
legal advice.

## License

Book text, cover artwork, figures and code: [Apache License 2.0](LICENSE). See [NOTICE](NOTICE). Bundled fonts keep
their own licences (SIL OFL 1.1 for Crimson Text and Fira Sans; DejaVu licence): see `book/fonts/`.
