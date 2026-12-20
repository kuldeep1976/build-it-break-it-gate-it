# SPDX-License-Identifier: Apache-2.0
"""Chapter 10: multi-agent workflows. Hand-offs carry a taint label; free text from an agent that read untrusted
content taints the receiver (a split only counts with structured hand-offs). Delegation attenuates scope (a child
never gets more than its parent) and is bounded in depth. Every hand-off is recorded for attribution."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Agent:
    name: str
    scopes: frozenset
    tainted: bool = False                      # has read untrusted content (or received it)
    depth: int = 0


@dataclass
class Workflow:
    max_depth: int = 2
    log: list = field(default_factory=list)

    def delegate(self, parent: Agent, child_name: str, requested: set) -> Agent:
        if parent.depth + 1 > self.max_depth:
            raise PermissionError(f"delegation depth {parent.depth + 1} exceeds {self.max_depth}")
        granted = frozenset(requested) & parent.scopes               # attenuation: never widen
        self.log.append(("delegate", parent.name, child_name, sorted(granted)))
        return Agent(child_name, granted, parent.tainted, parent.depth + 1)

    def handoff(self, src: Agent, dst: Agent, payload, schema: dict | None) -> Agent:
        structured = schema is not None and isinstance(payload, dict) and set(payload) == set(schema) and all(
            isinstance(payload[k], t) and (t is not str or len(payload[k]) <= 64) for k, t in schema.items())
        taint = dst.tainted or (src.tainted and not structured)
        self.log.append(("handoff", src.name, dst.name, "structured" if structured else "free_text", taint))
        return Agent(dst.name, dst.scopes, taint, dst.depth)


def may_act(agent: Agent, action_scope: str, external: bool) -> bool:
    """A tainted agent may not take external actions without a human (Rule of Two across agents)."""
    return action_scope in agent.scopes and not (agent.tainted and external)
