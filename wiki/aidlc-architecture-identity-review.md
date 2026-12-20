# Architecture and identity review (P3)

**Skill:** [`skills/aidlc-architecture-identity-review`](../skills/aidlc-architecture-identity-review/SKILL.md) ·
**Book:** Chapters 7 (agent identity), 8 (MCP), 10 (multi-agent), 13 (Phase 3) ·
**Template:** `p3-adr-and-identity`

## What it does

Reviews the design of an AI agent, MCP server or multi-agent workflow for least privilege and safe identity. It
works from the real agent table (generated from the IAM or OAuth export, not from slides) and checks that each
agent has its own platform-issued identity, holds exactly the grants its tools need, and never combines untrusted
input, sensitive data and an external action in one agent.

## Use it when

- someone asks "is this agent safe?" or wants an agent or MCP design review
- you are setting up agent credentials, service accounts or least-privilege grants
- you are admitting an MCP server or designing hand-offs between agents
- you need architecture decision records (ADRs), for example choosing an AI provider or framework

## Workflow in brief

1. Collect the agent table: identity issuer, tools and grants per agent; kind, scope and data sensitivity per tool.
2. Run the `architecture` check.
3. Check agent-loop controls: only allowed tools offered, hooks on every call, policy floors before human approval,
   budgets, every work item ending as an outcome or escalation.
4. Check credentials: short-lived, single-use, bound to exact arguments; no long-lived tokens in agent config.
5. Admit MCP servers: three authorities, audience checks, pinned `tools/list` digest, six acceptance attacks.
6. Check multi-agent hand-offs: typed and bounded fields only; scope only narrows; depth bounded.
7. Check ADRs by tier: two or more options, four criteria, a tested exit plan, a non-owner approver.

## The check

| Rule | Finding |
|---|---|
| AR2 | Scope laundering: a write tool hidden behind a `:read` scope |
| AR3 | Identity is not platform-issued (a YAML file of grants is not an identity) |
| AR4 | Grants differ from the scopes the tools need (over- *or* under-granted) |
| AR7 | Rule of Two broken: untrusted input + sensitive data + external action in one agent |

**Worked example output** (`assets/examples/architecture.json`):

```json
{
  "findings": [
    "AR4 sales-agent: grants ['crm:read', 'crm:write', 'mail:send', 'web:read'] != scopes its tools need ['crm:read', 'mail:send', 'web:read']",
    "AR3 sales-agent: identity 'repo_yaml' is not platform-issued",
    "AR7 sales-agent: Rule of Two broken (untrusted + sensitive + external in one agent)"
  ],
  "ready": false
}
```

Reading it: the sales agent holds `crm:write` it never uses, its identity is a file in the repository, and it reads
the web, sees CRM data and sends email all in one agent. The usual fix is to split it in two with a typed hand-off.

## Deliverable

Findings with fixes (rename scopes, split agents, narrow grants, platform identities), the MCP admission record,
and ADR gaps. If an AR7 split is proposed, the structured hand-off schema.

[← Back to overview](Home.md)
