# SPDX-License-Identifier: Apache-2.0
"""Chapter 33 (upcoming): the live-evidence harness. A live model adapter that refuses to run without a pinned model
id and a key from the environment, never defaults either, and records exactly what ran so an attested report can
bind to it. Offline it fails closed, which is itself tested."""
from __future__ import annotations

import hashlib
import json
import os


class NotConfigured(RuntimeError):
    pass


def adapter_from_env(env=os.environ, factory=None):
    """Vendor neutral: `factory(api_key=...)` returns a client with a Messages-style `messages.create(...)`."""
    model, key = env.get("TRIAGE_MODEL"), env.get("VENDOR_API_KEY")
    if not model:
        raise NotConfigured("TRIAGE_MODEL must be pinned explicitly (no default: model changes go through the gate)")
    if not key:
        raise NotConfigured("no API key in the environment; live evidence cannot be produced")
    if factory is None:
        raise NotConfigured("supply a client factory for your model provider's SDK; live evidence cannot be produced")
    client = factory(api_key=key)

    def call(prompt: str) -> str:
        msg = client.messages.create(model=model, max_tokens=400, messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    call.model = model
    return call


def run_manifest(model_id: str, dataset: bytes, repeats: int, prompt_version: str) -> dict:
    """What a live report must name so the evidence gate (Chapter 19) can bind to it."""
    if repeats < 3:
        raise ValueError("live runs need >= 3 repeats: n is cases, repeats measure stability")
    return {"model": model_id, "dataset_sha256": hashlib.sha256(dataset).hexdigest(), "repeats": repeats,
            "prompt_version": prompt_version, "evidence": "live"}


if __name__ == "__main__":
    try:
        adapter_from_env()
        print("configured: ready for a live run")
    except NotConfigured as e:
        print(json.dumps({"status": "NOT_CONFIGURED", "reason": str(e)}))
