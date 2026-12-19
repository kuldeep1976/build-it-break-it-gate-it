# SPDX-License-Identifier: Apache-2.0
"""Chapter 18: framework anchors are claims, so lint them. Every citation must state its version, cite a subcategory
in a pinned registry, and have a recorded fit review; a reviewed 'mismatch' may not be cited, and an artefact whose
anchors are all 'partial' has no primary home. (IDs and titles here are illustrative; pin your own from the source.)"""
from __future__ import annotations

import re

VERSIONS = ("AI RMF 1.0", "SI RMF 2.0 ipd")
ANCHOR = re.compile(r"^NIST (?:(?P<ver>" + "|".join(map(re.escape, VERSIONS)) + r") )?(?P<id>(GOVERN|MAP|MEASURE|MANAGE) \d+\.\d+)$")


def lint(spine: dict, registry: set, review: list[dict]) -> list[str]:
    verdicts = {}
    for r in review:                                       # a list, so duplicates are seen, not overwritten
        key = (r["artefact"], r["id"])
        if key in verdicts:
            return [f"A0 duplicate review for {key}"]
        verdicts[key] = r["verdict"]
    out = []
    for art, anchors in spine.items():
        ids = []
        for a in anchors:
            m = ANCHOR.match(a)
            if not m:
                out.append(f"A1 {art}: cannot parse {a!r}"); continue
            if not m.group("ver"):
                out.append(f"A2 {art}: {a!r} states no framework version")
            if m.group("id") not in registry:
                out.append(f"A3 {art}: {m.group('id')} not in the pinned registry")
            v = verdicts.get((art, m.group("id")))
            if v is None:
                out.append(f"A4 {art}: {m.group('id')} never fit-reviewed")
            elif v == "mismatch":
                out.append(f"A5 {art}: cites {m.group('id')}, reviewed as a mismatch")
            ids.append(v)
        if ids and all(v == "partial" for v in ids):
            out.append(f"A6 {art}: every anchor is partial; cite the subcategory it primarily evidences")
    return out
