# Phase 5: Development, Prompts and Guardrails

**Learning objective.** Build the system so that its behaviour-changing parts (prompts, model choice, tools and guardrails) are versioned, reviewed and graded as controls before testing begins.

## Why this matters

In AI systems, much of the "code" is not code: a prompt edit, a new model version or a loosened guardrail threshold changes behaviour as much as a code change does. If those edits bypass review, every later gate is checking a system that no longer exists.

## Core concepts

**Prompts are code.**

- Store prompts in the repository.
- Hash every version, and let production load only an approved hash.
- The author never approves their own prompt.
- Keep system prompts free of secrets and of anything you would mind being printed.

**Model selection is an ADR** (Chapter 13). Compare at least two options on security, cost, data residency and exit. Pin the exact version. Record why a smaller or cheaper model was or was not good enough, with evaluation evidence (Chapter 16).

**The tool risk checklist.** For each tool, record:

- kind (read, write or external) and its scope;
- the sensitivity of what it touches, and whether its output is untrusted;
- whether its effects can be reversed, and whether a human must approve;
- its rate limits.

For the toolset as a whole, check composition: the Rule of Two and scope laundering.

**The guardrail register.** Every guardrail is judged, not counted, with three questions:

1. **What does it read?**
2. **Who can write that?** If the model, agent or user writes it, the guardrail can be steered.
3. **What happens when it fails or is fooled?** Fail-open means it is not a control.

| Grade | Meaning |
|---|---|
| NOT_A_CONTROL | A claim made by the model, or a check that fails open |
| CONDITIONAL | A detector of attacker content, or a control without a passed attack test |
| RELIED_ON | Integrity-protected inputs, fails closed, passed attack test (k/n reported) |

**Rule:** every Critical harm in the threat model needs at least one RELIED_ON guardrail. A threat cannot be "mitigated" by CONDITIONAL guardrails alone.

## Practical demonstration

```python
reg.approve(h, approver="alice", author="alice")   # PermissionError
grade({"failure": "fail_open", ...})               # NOT_A_CONTROL
grade({"detects_attacker_content": True, ...})     # CONDITIONAL
critical_harms_covered(register, {"HM-02", "HM-03"})   # ['HM-03'] has no relied-on guardrail
```

## Security, privacy and governance

- A "confidence threshold" from the model is NOT_A_CONTROL: the model writes its own confidence.
- A human approval is NOT_A_CONTROL until it is measured with known-answer canaries (Chapter 24).
- ISO/IEC 42001 Annex A controls on system development and documentation map naturally to the prompt registry and the register.

**Running example.** SYS-02's register: the row-level-security audience floor is RELIED_ON (the writer is an HR administrator, it fails closed, and the attack test passed 9/9), while the ingestion directive screen is CONDITIONAL. HM-03 (an answer that changes an employee's entitlement) has no RELIED_ON guardrail yet, so the threat model cannot mark it mitigated.

## Enterprise use case

Ask a team for its guardrail list and run the three questions live. Most lists shrink by half once claims and fail-open checks are removed.

## Key takeaways

- Prompts, models and guardrails are code: versioned, reviewed, pinned.
- Guardrails are graded by what they read, who writes it, and how they fail.
- Every Critical harm needs a relied-on guardrail.

## Practical questions

1. Put one of your system prompts through the registry: who authors it, who approves it, and how does production load it?
2. Grade three guardrails from a product you use.
3. Write the ADR comparison for two candidate models for SYS-01A.
4. Why is "the model reports low confidence" never a control?
