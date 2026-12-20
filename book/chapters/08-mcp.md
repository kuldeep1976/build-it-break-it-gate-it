# MCP: Securing the Model Context Protocol

**Learning objective.** Put an MCP server behind an edge that enforces three independent authorities, and verify authorisation again where the tool runs.

## Why this matters

The 2026-07-28 MCP specification is stateless, deprecates dynamic client registration in favour of client ID metadata documents, forbids token passthrough, and requires `Mcp-Method`/`Mcp-Name` headers. In the lab, the official Python SDK (version 2.3.0) **silently dropped undeclared tool arguments**, so an edge that authorised "the call" could authorise different arguments from the ones that ran.

## Core concepts

**Three authorities, all required.**

```
user delegation (OAuth token: sub, scope, aud = this server)
      ∩ agent grant (client_id = one metadata document per agent)
      ∩ per-call credential (broker, because tokens never pass through)
```

**Edge rules (pure function, easy to test).**

| Rule | Result |
|---|---|
| E3 wrong issuer, audience or expiry | 401 |
| E4 header method ≠ body method | 400 |
| E5 unknown or retired agent | 403 |
| E6 user lacks the scope | 403 + step-up challenge listing every needed scope |
| E7 agent lacks the grant | 403, **no** challenge |
| E8 state handle belongs to another user | 403 |

Only a user-scope gap gets a challenge: consent cannot fix identity design, and challenging would let an injected agent manufacture consent prompts.

**Verify at the point of use (E9).** The tool recomputes (tool, sha256 of the arguments it actually received) and compares it with the plan the edge approved. No plan means refuse. This catches argument dropping, parser differentials and a server mounted without its middleware.

**Host-side pinning.** The client pins `sha256(tools/list)` at bind time and refuses and escalates on drift (rug-pull defence).

## Practical demonstration

```python
# E7: agent grant missing, plain 403
call(tok())
# E6: step-up challenge with the needed scope
call(tok(scope={"vuln:read"}), agent_grants=...)
```

## Security, privacy and governance

- Pin the SDK exactly and by hash. An SDK upgrade is a security change that re-runs the attack pack.
- Raise deliberate refusals as tool errors, not crashes, so operations can tell refusals from failures.

**Running example.** SYS-01A reaches the ticket system through an MCP server. The triage agent's `client_id` has the `ticket:draft` grant; a reader agent with a user who holds the same scope still gets a plain 403 (E7), because consent cannot fix the reader's identity design.

## Enterprise use case

**MCP server acceptance test (45 minutes).** Run six attacks against the vendor's server: token passthrough, wrong audience, header desync, handle swap, reader filing a write, smuggled argument. Ask: are unknown arguments rejected or ignored? Is authorisation re-checked where the tool runs?

## Key takeaways

- Three authorities, not one.
- Challenge only what consent can fix.
- Authorise at the edge, verify at the point of use.

## Practical questions

1. Why must an agent-grant gap never produce a `WWW-Authenticate` challenge?
2. Your MCP SDK ignores unknown arguments. Write the attack, then the control.
3. Draft the protected-resource metadata for a read-mostly server. Which scopes do you advertise?
4. How would you detect a tool-description change in a third-party MCP server you use?
