# SPDX-License-Identifier: Apache-2.0
"""Chapter 16: an MCP resource-server edge as a pure decision function. Three authorities must all agree: the user's
delegation (token scopes), the agent's grant (client_id) and, downstream, a per-call credential. Only a user-scope gap
gets a step-up challenge; an agent-grant gap is a plain 403 (consent cannot fix identity design). Handles are bound
to the token subject. The plan handed downstream carries no token."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Token:
    iss: str
    aud: list
    sub: str
    client_id: str
    scope: set
    exp: float


def decide(tok: Token, *, now: float, tool: str, tool_scopes: dict, agent_grants: dict, retired: set,
           handle_owner: str | None, header_method: str, body_method: str,
           issuer: str = "https://as.example", resource: str = "https://mcp.example/triage") -> dict:
    if header_method != body_method:
        return {"status": 400, "rule": "E4 header/body mismatch"}
    if tok.iss != issuer or resource not in tok.aud or tok.exp <= now:
        return {"status": 401, "rule": "E3 issuer, audience or expiry"}
    if tok.client_id in retired or tok.client_id not in agent_grants:
        return {"status": 403, "rule": "E5 unknown or retired agent"}
    need = tool_scopes[tool]
    if need not in tok.scope:
        return {"status": 403, "rule": "E6 user scope", "www_authenticate": f'error="insufficient_scope" scope="{need}"'}
    if need not in agent_grants[tok.client_id]:
        return {"status": 403, "rule": "E7 agent grant (no challenge)"}
    if handle_owner is not None and handle_owner != tok.sub:
        return {"status": 403, "rule": "E8 handle belongs to another user"}
    return {"status": 200, "plan": {"agent": tok.client_id, "tool": tool, "scope": need, "sub": tok.sub}}
