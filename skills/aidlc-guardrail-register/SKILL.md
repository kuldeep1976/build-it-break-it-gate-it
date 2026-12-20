---
name: aidlc-guardrail-register
description: "Build and grade an AI guardrail register (Phase 5): judge every claimed guardrail with three questions (what does it read, who can write that, what happens when it fails) and grade it NOT_A_CONTROL, CONDITIONAL or RELIED_ON; check every Critical harm has a relied-on control; and design 'LLM proposes, policy disposes' controls: strict output contracts, spotlighting untrusted text, deterministic policy floors from facts, fail-closed handling, hash-chained audit logs, a prompt registry with author/approver separation and pinned model versions. Use whenever someone lists their AI guardrails, asks whether a prompt-injection filter or 'the model is instructed not to' is enough, wants to secure LLM output used in decisions, or needs prompt and model change control."
license: Apache-2.0
---

# Guardrail register and secure LLM decision design (Phase 5)

## Workflow

1. **Collect the claimed guardrails** and map each to the harms it is meant to stop.
2. **Ask the three questions** for each: what does it read; who can write that (model, agent and user are attacker-steerable); what happens on failure or when fooled (fail open = not a control).
3. **Grade with `guardrails`.** NOT_A_CONTROL: a model claim (confidence scores, "the model is told not to") or anything fail-open. CONDITIONAL: detectors of attacker content (injection classifiers, keyword filters), or any control without a passed attack test. RELIED_ON: inputs not attacker-writable, fails closed, attack test passed k/n with k = n. Detectors are never better than CONDITIONAL.
4. **Coverage.** Every Critical harm needs at least one RELIED_ON guardrail; otherwise the threat model cannot mark it mitigated.
5. **Design missing controls with the pattern** "the LLM proposes, policy disposes": strict contract (exact keys, known values, same subject, bounded strings; reject, never coerce); spotlight untrusted text with per-call nonce tags; a deterministic floor computed from facts the model cannot write (unknown = worst; floors only raise); every failure fails closed to a human, never silently; hash-chained audit recording which path decided, with the head anchored externally; measure raw model and full system separately (a rising rescue count is a security signal).
6. **Change control.** Prompts in the repository, hashed; author never approves own prompt; production loads approved hashes only. Model choice is an ADR with evaluation evidence; pin exact versions.
7. **Agents.** Human approval is CONDITIONAL until measured with canaries (see `aidlc-operations-incident`).

## Deliverable

The register (`assets/templates/p5-guardrail-register.md`) with grades, the uncovered Critical harms, and concrete control designs with their attack tests.

## Running the checks

The checks are bundled in `scripts/` (Python 3.11+, standard library only; PyYAML only if you feed YAML).

```bash
python3 scripts/aidlc_check.py list                      # all commands and their input keys
python3 scripts/aidlc_check.py <command> input.json      # prints JSON; '-' reads stdin
```

Worked inputs for this skill's commands are in `assets/examples/`; copy one and edit it rather than writing input from scratch. The checks are deterministic: they decide *whether a record is complete, bound and consistent*. Judgement about whether a design is *right* stays with the people named in the record, so always present the findings with your own explanation, not as a verdict on their own.

Commands used by this skill:
- `guardrails`: see `assets/examples/guardrails.json`

## Principles behind every check

- **Unknown means worst.** A missing tier, label, approval or answer is scored as the riskiest value, because that is what an attacker or a data error will exploit. Say this when a result surprises the user.
- **The model proposes, code disposes.** No control may depend on the model behaving well; ask "what happens if the model obeys the attacker?"
- **A claim is not evidence.** A control counts when a test shows what it catches, bound to the version that ships.
- **Synthetic data in examples.** Use the user's real data only if they have said it may be used; never paste client data into examples you keep.

## Source

Based on *Build It, Break It, Gate It: A Practical Guide to Secure AI Development* (Kuldeep Tomar, Apache 2.0), github.com/kuldeep1976/build-it-break-it-gate-it. Framework and regulatory references must be verified against current primary sources before client use; nothing here is legal advice.
