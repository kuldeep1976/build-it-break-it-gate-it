# AIDLC skills

Six Claude skills that turn the book's lifecycle checks into reusable assistants. Each skill packages a workflow
from one part of the book, the matching template, worked example inputs, and the deterministic checks from
[`code/aidlc`](../code/aidlc), so Claude (or you, from the command line) can review a real record and say what is
missing.

For a full walk-through of every skill, see the **[skills wiki](../wiki/Home.md)**.

| Skill | Lifecycle phase | Book chapters | Checks it runs |
|---|---|---|---|
| [`aidlc-architecture-identity-review`](aidlc-architecture-identity-review/SKILL.md) | P3 Architecture and identity | 7, 8, 10, 13 | `architecture` |
| [`aidlc-guardrail-register`](aidlc-guardrail-register/SKILL.md) | P5 Development and guardrails | 5, 15 | `guardrails` |
| [`aidlc-evaluation-gate`](aidlc-evaluation-gate/SKILL.md) | P6 Test and evaluation | 16–19 | `eval-score`, `stats-gate`, `sample-size`, `mcnemar` |
| [`aidlc-threat-model-lint`](aidlc-threat-model-lint/SKILL.md) | P7 Threat modelling | 2, 20, 21 | `threat-model` |
| [`aidlc-regulatory-framework-map`](aidlc-regulatory-framework-map/SKILL.md) | Regulation and frameworks | 28, 29 | `regmap`, `anchors` |
| [`aidlc-governance-operating-model`](aidlc-governance-operating-model/SKILL.md) | P10 and governance | 27, 30, 31 | `raci`, `inventory`, `change`, `drift` |

## Folder layout

```
skills/
├── <skill-name>/
│   ├── SKILL.md              instructions Claude follows (workflow, deliverable, principles)
│   ├── assets/examples/      worked JSON inputs, one per check
│   ├── assets/templates/     the phase record template (Markdown and Word), where the skill has one
│   └── scripts/              aidlc_check.py and a standalone copy of the aidlc package
└── packages/
    └── <skill-name>.skill    the same skill zipped, ready to upload to Claude
```

## Install

- **Claude apps:** upload the file from [`packages/`](packages) as a skill in Claude's settings (where your plan
  and organisation allow custom skills).
- **Claude Code:** copy a skill folder to `~/.claude/skills/` (for you) or `.claude/skills/` (for one project).
- **No Claude at all:** run the checks directly, as below.

## Try a check from the command line

Python 3.11 or later, standard library only.

```bash
cd skills/aidlc-evaluation-gate
python3 scripts/aidlc_check.py list                                        # every command and its input keys
python3 scripts/aidlc_check.py stats-gate assets/examples/stats-gate.json  # verdict: INSUFFICIENT_EVIDENCE
```

Copy an example, edit it to describe your system, and run it again.

## Notes

- The bundled `scripts/aidlc` package carries the same check logic as [`code/aidlc`](../code/aidlc). It uses
  absolute imports so it runs without installing anything, and leaves out the book's project and live-call modules.
- All example data is synthetic. Regulatory and framework references must be checked against current primary
  sources before use; nothing here is legal advice.
- Licensed under Apache 2.0, like the rest of the repository.
