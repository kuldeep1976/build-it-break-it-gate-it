# Agent Identity and Call-Scoped Credentials

**Learning objective.** Separate what an agent is offered from what it is allowed to do, and give every executed call its own short-lived, argument-bound credential.

## Why this matters

In the identity lab, a "retired" legacy agent that still existed in configuration could be run directly and emailed asset data. Adding `send_email` to the triage agent's manifest also emailed asset data, past every hook. The manifest was the only source of truth, and anyone who could edit it could widen the agent.

## Core concepts

**Two sources of truth that must agree.** The tool manifest says what is offered. An independent grant (in production, IAM or workload-identity policy owned outside the agent team) says what may run.

**Call-scoped credentials.** For each call, the broker mints a credential bound to (agent, tool, scope, sha256(arguments)):

- single use, popped on redemption;
- short TTL (60 seconds in the lab);
- scope must be in the grant;
- never shown to the model and never written to the audit log (only a short ID).

The executor refuses to run without one. The loop's own fetches are brokered too.

**Retirement is a record.** Retired identities are refused before any model call, even if someone re-adds them to a manifest. Their declared findings still escalate.

**Least privilege is a release rule.** The grants digest is signed into the release profile, and grants must equal exactly the scopes the tools need.

## Practical demonstration

```python
tok = b.mint("triage-01", "create_ticket", "ticket:draft", {"p": "P1"})
# Refused: bound to other args
b.redeem(tok, "triage-01", "create_ticket", "ticket:draft", {"p": "P4"})
```

## Security, privacy and governance

- Agentic tooling is already being used to harvest API keys from public repositories. A 60-second, single-use, argument-bound credential is worth one call to an attacker.
- Map to production: an IRSA role per agent with an STS session policy per call, or Vault dynamic secrets.
- Residual: someone who can edit both the manifest and the grants can still widen an agent. A third signer (an IAM owner) for the grants closes it.

**Running example.** SYS-06's actor agent gets its own identity and a grant for `isolate_host` only. Each isolation request mints a credential bound to the host ID; a credential issued for one host cannot isolate another.

## Enterprise use case

**"Show me where your agent's credentials come from" (20 minutes).** Who can widen them? Is the tool list the same file as the permission list? Which identities are unused but not retired?

## Key takeaways

- The offer and the permission must be separate, and both must agree.
- One credential per call, bound to its arguments.
- Retire identities by record, not by forgetting them.

## Practical questions

1. Change the grant to include `mail:send` and re-run the injected model. Which control still stops the email?
2. Why bind the credential to a hash of the arguments rather than to the tool alone?
3. How would you implement call-scoped credentials on your cloud platform?
4. List the identities in one of your environments that are unused but not retired.
