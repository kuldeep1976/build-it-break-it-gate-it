# The Bounded Agent Loop

**Learning objective.** Build an agent loop in which the model proposes tool calls and code decides whether each one runs, with fixed hooks, a fact-ledger floor before any human, budgets and a completeness guarantee.

## Why this matters

An agent turns text into actions. In the first agent lab, a human approver approved an attacker-shaped P4 downgrade. Human approval alone is not a control when the request itself was shaped by injected text.

## Core concepts

**Effective authority = user scopes ∩ agent capabilities ∩ bound intent.** Only the intersection is offered to the model. A tool that is never offered is the strongest control.

**Fixed hooks, every call:**

| Hook | Decision |
|---|---|
| H1 offered | Is the tool in the offered set? |
| H3 schema | Exact arguments, validated (strict types are not authorisation) |
| H4 loop | Identical call repeated → halt |
| H5b floor | Below the floor computed from the **fact ledger** → deny with the minimum |
| H5 approval | Writes and Rule-of-Two cases need approval; timeout or error = deny; external tools hard-denied after an injection flag |
| H6 re-authorise | Scope still present at execution time |
| H8 admit | Results spotlighted; directive language flagged |

**The fact ledger.** Facts come only from structured results of tools the loop executed, with provenance (tool call ID and result hash). Model arguments and prose never set a floor. Conflicting observations keep the riskier value.

**The floor sits before the human.** Humans only see requests that already meet the floor. Arguments are never changed after approval.

**Budgets are security controls,** with maximums and minimums: iterations, tool calls, tokens, wall time, consecutive errors, floor denials.

**Completeness invariant.** Every declared finding (from the scanner, not from the model) ends as a ticket or an escalation, whatever the model, budget or reviewer did. A human "no" escalates; it does not drop.

## Practical demonstration

```python
r = run(injected_model(), env(), agent_tools=TRIAGE, user_scopes=ALL,
        approver=lambda *a: "approve",
        findings=["CVE-2099-0666"])
# P4 denied by H5b, send_email never offered (H1), the P1 retry is filed
```

## Security, privacy and governance

- OWASP Agentic ASI01 (goal hijack), ASI02 (tool misuse) and ASI09 (human-agent trust exploitation) map directly onto H1–H8.
- Tokens and internal hostnames must never appear in model-visible messages. Test for it.

**Running example.** SYS-01A is offered `lookup_cve`, `lookup_asset` and `create_ticket`, never `send_email`, even though the user's scopes include mail. When the injected model asks to email the asset list, H1 denies the call before any human is involved.

## Enterprise use case

Use the per-tool risk checklist: kind (read/write/external), scope, data sensitivity, untrusted output, reversibility, approval need, rate limits. Then add composition items such as the Rule of Two across the toolset.

## Key takeaways

- Don't offer what isn't needed. The model cannot misuse a tool it never sees.
- Floors from observed facts, before the human.
- Every finding ends somewhere a person will see.

## Practical questions

1. Remove the H5b check and run the injected model. What is filed?
2. Why must facts come from executed tool results and not from the model's arguments?
3. A reviewer is unavailable for an hour. What should the loop do with pending writes?
4. Write the offered set for an agent that drafts but never sends customer emails.
