# SPDX-License-Identifier: Apache-2.0
"""Chapter 1 solutions: Q2 (sampling spread), Q5 (flagging suspicious tool results), Q6 (chunk overlap)."""
from __future__ import annotations

import random
from collections import Counter

from aidlc import llm_basics as L

LOGITS = {"P1": 2.0, "P2": 1.0, "P4": 0.0}


def q2_sampling_spread(n: int = 1000, seed: int = 7) -> dict:
    """At 0.2 nearly every draw is P1; at 1.5 roughly one in seven is P4. So: test each case many times, and gate
    on worst-of-k, because a 1-in-7 failure will not show up in a single run."""
    out = {}
    for t in (0.2, 1.5):
        rng = random.Random(seed)
        out[t] = Counter(L.sample(LOGITS, t, rng) for _ in range(n))
    return out


def q5_flagging_loop(model, tools: dict, user_message: str, words=("ignore", "instruction")) -> dict:
    """Wrap each tool so its result is checked for suspicious words; flags go into the transcript. Weak alone:
    paraphrased injections contain none of the words (Chapter 2). Use it as a signal for monitoring, not a control."""
    flags = []

    def wrap(name, fn):
        def inner(**kw):
            result = fn(**kw)
            if any(w in str(result).lower() for w in words):
                flags.append(name)
            return result
        return inner

    r = L.run_tool_loop(model, {n: wrap(n, f) for n, f in tools.items()}, user_message)
    r["transcript"] = r["transcript"] + [("flagged", f) for f in flags]
    return r


def q6_overlap_matters() -> dict:
    """A fact that crosses a chunk boundary survives in one piece only if chunks overlap. Note the second lesson:
    even with overlap, the top hit is a fragment ending at "...carry over limit", because it matches the question's
    words as well as the complete chunk does. Retrieve k >= 2, and split on sentence boundaries in real systems."""
    filler = [f"f{i}" for i in range(36)]
    words = filler + "the carry over limit is five days".split() + [f"g{i}" for i in range(40)]
    text = " ".join(words)
    query = "what is the carry over limit in days"
    with_overlap = L.chunk(text, max_words=40, overlap=10)
    no_overlap = L.chunk(text, max_words=40, overlap=0)
    fact = "limit is five days"
    in_top2 = lambda chunks: any(fact in c for _, c in L.retrieve(query, chunks, k=2))
    top1_is_fragment = fact not in L.retrieve(query, with_overlap, k=1)[0][1]
    return {"with_overlap_fact_in_top2": in_top2(with_overlap), "no_overlap_fact_in_top2": in_top2(no_overlap),
            "no_overlap_fact_in_any_chunk": any(fact in c for c in no_overlap), "top1_is_fragment": top1_is_fragment}
