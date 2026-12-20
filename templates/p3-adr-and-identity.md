<!-- SPDX-License-Identifier: Apache-2.0 -->
# Phase 3: Architecture Decision Record and Identity Record

_Template from *Build It, Break It, Gate It*, Chapter 13. Copy, fill in, and keep it in the system's repository next to the code it describes. Bind it to the system version and commit._

## Header

- **ADR ID and category (provider / hosting and residency / orchestration / tool integration / identity / human oversight):** 
- **Context:** 
- **Decision:** 
- **Consequences:** 
- **Approver (not the owner) and date:** 

## Options (at least two)

| Option | Security | Cost | Data residency | Exit |
|---|---|---|---|---|
|   |   |   |   |   |

## Exit plan

| Replacement | Migration steps | Data export format | Tested time to switch |
|---|---|---|---|
|   |   |   |   |

## Agent identity table (from the real IAM/OAuth export)

| Agent ID | Identity issuer (platform) | Tools | Grants | Grants = tool scopes? (Y/N) | Untrusted / sensitive / external? |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

## Gate checklist

- [ ] No write or external tool behind a ':read' scope (AR2).
- [ ] Grants equal exactly the scopes the tools need (AR4).
- [ ] One platform-issued identity per agent (AR3).
- [ ] No agent combines untrusted input, sensitive data and external action (AR7).
- [ ] Each MCP server has an admission record with a pinned tools/list digest.
