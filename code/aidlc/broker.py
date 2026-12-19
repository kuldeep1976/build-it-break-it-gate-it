# SPDX-License-Identifier: Apache-2.0
"""Chapter 15: call-scoped credentials. The manifest decides what an agent is offered; an independent grant decides
what it may do. A credential is minted for exactly (agent, tool, scope, sha256(args)), single use, short TTL, and
never shown to the model. Retired identities are refused by record, even if someone re-adds them to a manifest."""
from __future__ import annotations

import hashlib
import json
import secrets
import time


class Refused(Exception):
    pass


class Broker:
    def __init__(self, grants: dict, retired: set, ttl_s: float = 60.0, clock=time.monotonic):
        self.grants, self.retired, self.ttl, self.clock, self._live = grants, retired, ttl_s, clock, {}

    @staticmethod
    def _h(args: dict) -> str:
        return hashlib.sha256(json.dumps(args, sort_keys=True).encode()).hexdigest()

    def mint(self, agent: str, tool: str, scope: str, args: dict) -> str:
        if agent in self.retired:
            raise Refused(f"{agent} is retired")
        if scope not in self.grants.get(agent, set()):
            raise Refused(f"{agent} has no grant for {scope}")
        token = secrets.token_urlsafe(24)
        self._live[token] = (agent, tool, scope, self._h(args), self.clock() + self.ttl)
        return token

    def redeem(self, token: str, agent: str, tool: str, scope: str, args: dict) -> None:
        rec = self._live.pop(token, None)                 # single use: popped before any check
        if rec is None:
            raise Refused("unknown or already used credential")
        if rec[:4] != (agent, tool, scope, self._h(args)):
            raise Refused("credential bound to a different call")
        if self.clock() > rec[4]:
            raise Refused("credential expired")
