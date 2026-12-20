# SPDX-License-Identifier: Apache-2.0
"""Chapter 1: the mechanics a security reader needs. Approximate token counting (and why it matters for budgets),
temperature as a reshaping of next-token probabilities (and why outputs vary), embeddings as vectors compared by
cosine similarity (a toy hash embedder: lexical, not semantic), and the shape of a tool call."""
from __future__ import annotations

import hashlib
import math
import random


def approx_tokens(text: str) -> int:
    """Rule of thumb for English: about 4 characters per token. Use the provider's counter for real budgets."""
    return max(1, len(text) // 4)


def softmax(logits: dict, temperature: float) -> dict:
    if temperature <= 0:                                    # greedy: all mass on the top token
        top = max(logits, key=logits.get)
        return {k: float(k == top) for k in logits}
    m = max(logits.values())
    e = {k: math.exp((v - m) / temperature) for k, v in logits.items()}
    z = sum(e.values())
    return {k: v / z for k, v in e.items()}


def sample(logits: dict, temperature: float, rng: random.Random) -> str:
    probs = softmax(logits, temperature)
    r, acc = rng.random(), 0.0
    for k, p in probs.items():
        acc += p
        if r <= acc:
            return k
    return k


def embed(text: str, dim: int = 64) -> list[float]:
    v = [0.0] * dim
    for w in text.lower().split():
        h = int(hashlib.sha256(w.encode()).hexdigest(), 16)
        v[h % dim] += 1.0 if (h >> 8) & 1 else -1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def tool_call(name: str, arguments: dict, call_id: str = "toolu_01") -> dict:
    """What a model returns when it wants a tool run. It is a request, not an action: your code decides."""
    return {"type": "tool_use", "id": call_id, "name": name, "input": arguments}
