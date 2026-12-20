# Installing and using the skills

## What a skill is

A skill is a folder with a `SKILL.md` file of instructions, plus any scripts and files those instructions use.
Claude reads the short description at the top of `SKILL.md` to decide when the skill applies, then follows the
workflow inside it. The AIDLC skills each contain:

| Part | What it is for |
|---|---|
| `SKILL.md` | The workflow, the deliverable and the principles, written for Claude |
| `scripts/aidlc_check.py` | Command-line entry point to the deterministic checks |
| `scripts/aidlc/` | A standalone copy of the book's `aidlc` package (standard library only) |
| `assets/examples/*.json` | One worked, synthetic input per check |
| `assets/templates/` | The phase record template in Markdown and Word (four of the six skills) |

## Install

**In the Claude apps.** Download the skill from [`skills/packages/`](../skills/packages) and upload the `.skill`
file as a custom skill in Claude's settings. Availability of custom skills depends on your plan and, for team
plans, your organisation's settings.

**In Claude Code.** Copy the skill folder:

```bash
git clone https://github.com/kuldeep1976/build-it-break-it-gate-it.git
mkdir -p ~/.claude/skills
cp -r build-it-break-it-gate-it/skills/aidlc-* ~/.claude/skills/
```

Use `.claude/skills/` inside a project instead if the skills should apply to that project only.

## Use with Claude

You do not need to name the skill; describe the task and Claude picks it up from the description. For example:

- "Here's our agent's tool list and IAM export. Is this agent safe to ship?" → architecture and identity review
- "These are our guardrails. Which ones can we actually rely on?" → guardrail register
- "We passed 20 out of 20 critical test cases. Can we release at a 0.90 threshold?" → evaluation gate (answer:
  not yet; 0.90 needs 29 cases with no failures)
- "Please check this threat model before the release board." → threat model lint
- "Which AI regulations apply to our HR chatbot in the EU and India?" → regulatory and framework map
- "Draft a RACI and an AI inventory check for our AI council." → governance operating model

Claude runs the relevant checks, then explains each finding and proposes a fix. Treat the output as review input
for the people who own the record, not as an approval.

## Use without Claude

Every check runs from the command line with Python 3.11 or later and no extra packages (PyYAML only if you feed
YAML).

```bash
cd skills/aidlc-threat-model-lint
python3 scripts/aidlc_check.py list                                            # all commands and input keys
python3 scripts/aidlc_check.py threat-model assets/examples/threat-model.json  # run the worked example
cat my-threat-model.json | python3 scripts/aidlc_check.py threat-model -       # '-' reads stdin
```

Each skill's `scripts/` folder contains the full checker, so `list` shows all 22 commands, including ones used by
other skills or by the book's chapters (for example `intake`, `release-profile`, `readiness`, `deploy`, `ops`).

### Exercise for learners

1. Pick a chapter from the table on the [overview page](Home.md).
2. Run that skill's worked example and read the findings.
3. Fix the example JSON so that every finding goes away, then run it again.
4. Compare your fix with the chapter's worked solution in [`code/solutions/`](../code/solutions).

## Skills mentioned but not included

Some `SKILL.md` files refer to companion skills that are not part of this repository: `aidlc-intake-tiering`,
`aidlc-operations-incident`, `ai-app-threat-model-redteam` and `dpdp-saas-implementation`. The six skills here work
on their own; the book chapters cover those topics (intake in Chapter 11, operations and incidents in Chapters
24–26, red teaming in Chapter 21).
