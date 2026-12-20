# SPDX-License-Identifier: Apache-2.0
"""Chapter 25: traces for AI systems without a dependency. Spans use OpenTelemetry GenAI-style attribute names,
prompts and completions are redacted by default (hash + length, not content), and cost is aggregated per run.
If opentelemetry-sdk is installed, export() hands the same spans to a real tracer."""
from __future__ import annotations

import hashlib
import time
import uuid
from contextlib import contextmanager


class Tracer:
    def __init__(self, capture_content: bool = False, clock=time.monotonic):
        self.spans, self.capture, self.clock, self._stack = [], capture_content, clock, []

    @contextmanager
    def span(self, name: str, **attrs):
        sid = uuid.uuid4().hex[:16]
        parent = self._stack[-1] if self._stack else None
        rec = {"name": name, "span_id": sid, "parent": parent, "attrs": dict(attrs), "start": self.clock()}
        self._stack.append(sid)
        try:
            yield rec
            rec["status"] = "OK"
        except Exception as e:
            rec["status"] = f"ERROR {type(e).__name__}"
            raise
        finally:
            rec["end"] = self.clock(); self._stack.pop(); self.spans.append(rec)

    def content(self, text: str) -> dict:
        if self.capture:
            return {"text": text}
        return {"sha256": hashlib.sha256(text.encode()).hexdigest()[:16], "chars": len(text)}

    def model_call(self, rec: dict, model: str, prompt: str, completion: str, tokens_in: int, tokens_out: int):
        rec["attrs"].update({"gen_ai.request.model": model, "gen_ai.usage.input_tokens": tokens_in,
                             "gen_ai.usage.output_tokens": tokens_out, "prompt": self.content(prompt),
                             "completion": self.content(completion)})


def cost_by_run(spans: list[dict], usd_in: float, usd_out: float) -> float:
    t_in = sum(s["attrs"].get("gen_ai.usage.input_tokens", 0) for s in spans)
    t_out = sum(s["attrs"].get("gen_ai.usage.output_tokens", 0) for s in spans)
    return round(t_in / 1e6 * usd_in + t_out / 1e6 * usd_out, 6)
