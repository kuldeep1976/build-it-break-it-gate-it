---
name: aidlc-architecture-identity-review
description: "Review the architecture and identity design of an AI system or agent (Phase 3): architecture decision records with options, security/cost/residency/exit criteria and exit plans; one platform-issued identity per agent; least-privilege grants both ways; scope laundering (a write tool behind a ':read' scope); the Rule of Two (untrusted input + sensitive data + external action in one agent); call-scoped credentials; MCP server admission with acceptance attacks and pinned tool lists; and multi-agent hand-offs that stop prompt-injection taint. Use for any agent or MCP design review, 'is this agent safe', least-privilege for AI agents, agent credentials or service accounts, MCP server security, multi-agent workflow design, or choosing between AI providers or frameworks."
license: Apache-2.0
---

# Architecture and identity review (Phase 3)

## Workflow

1. **Get the real agent table**, generated from the IAM/OAuth export, not from slides: per agent, identity issuer, tools, grants. Per tool: kind (read/write/external), scope, and whether it returns untrusted text or touches sensitive data.
2. **Run `architecture`.** Findings: AR2 scope laundering, AR3 identity not platform-issued (a YAML file of grants is not an identity), AR4 grants ≠ the scopes the tools need (over- *and* under-grant), AR7 Rule of Two broken.
3. **Agent loop controls** (check the design against these): only user ∩ agent ∩ task tools are *offered*; fixed hooks on every call (offered? schema? loop? floor from observed facts? approval, with timeout = deny?); floors sit *before* the human approver; budgets with minimums and maximums; every declared work item ends as an outcome or an escalation.
4. **Credentials.** Offer (manifest) and permission (independent grant owned outside the agent team) must both agree. Writes use short-lived, single-use credentials bound to the exact arguments; retired identities are refused by record. No long-lived tokens in agent config.
5. **MCP servers.** Three authorities (user delegation, agent grant, per-call credential); audience checked, no token passthrough; only user-scope gaps get a step-up challenge; arguments re-verified where the tool runs; `tools/list` digest pinned at admission. Run the six acceptance attacks: token for another audience, expired token, header/body method mismatch, another user's handle, reader agent writing, smuggled undeclared argument.
6. **Multi-agent.** Hand-offs carry only typed, bounded fields; free text from an agent that read untrusted content taints the receiver; delegated scope only narrows; delegation depth is bounded; every action attributable to one identity. Agent discovery must be opt-in and scoped.
7. **ADRs.** Required categories by tier (T1 provider, hosting/residency; T2 + orchestration, tool integration, identity; T3 + human oversight), each with ≥2 options, four criteria, an exit plan with a tested switch time, and a non-owner approver. Template: `assets/templates/p3-adr-and-identity.md`.

## Deliverable

Findings with fixes (rename scopes, split agents, narrow grants, platform identities), the MCP admission record, and ADR gaps. If an AR7 split is proposed, specify the structured hand-off schema.

For a full adversarial engagement against the running system, hand off to the `ai-app-threat-model-redteam` skill.

## Running the checks

The checks are bundled in `scripts/` (Python 3.11+, standard library only; PyYAML only if you feed YAML).

```bash
python3 scripts/aidlc_check.py list                      # all commands and their input keys
python3 scripts/aidlc_check.py <command> input.json      # prints JSON; '-' reads stdin
```

Worked inputs for this skill's commands are in `assets/examples/`; copy one and edit it rather than writing input from scratch. The checks are deterministic: they decide *whether a record is complete, bound and consistent*. Judgement about whether a design is *right* stays with the people named in the record, so always present the findings with your own explanation, not as a verdict on their own.

Commands used by this skill:
- `architecture`: see `assets/examples/architecture.json`

## Principles behind every check

- **Unknown means worst.** A missing tier, label, approval or answer is scored as the riskiest value, because that is what an attacker or a data error will exploit. Say this when a result surprises the user.
- **The model proposes, code disposes.** No control may depend on the model behaving well; ask "what happens if the model obeys the attacker?"
- **A claim is not evidence.** A control counts when a test shows what it catches, bound to the version that ships.
- **Synthetic data in examples.** Use the user's real data only if they have said it may be used; never paste client data into examples you keep.

## Source

Based on *Build It, Break It, Gate It: A Practical Guide to Secure AI Development* (Kuldeep Tomar, Apache 2.0), github.com/kuldeep1976/build-it-break-it-gate-it. Framework and regulatory references must be verified against current primary sources before client use; nothing here is legal advice.
