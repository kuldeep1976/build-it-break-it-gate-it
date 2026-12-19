# SPDX-License-Identifier: Apache-2.0
"""Chapter 19: pin every input to your evidence build. A source not pinned is refused unless the operator explicitly
trusts it on first use; a digest mismatch is always refused; a source may write only where it declares, and never
into the files that decide what counts as evidence."""
from __future__ import annotations

import hashlib

PROTECTED = ("tools/assemble.py", "tools/assembly.yaml", "tools/source_pins.yaml", "tools/tests/", ".github/",
             "Makefile", "requirements")


class Refused(Exception):
    pass


def check_source(name: str, data: bytes, pins: dict, tofu: bool = False) -> str:
    digest = hashlib.sha256(data).hexdigest()
    want = pins.get(name)
    if want is None and not tofu:
        raise Refused(f"{name}: unpinned")
    if want is not None and want != digest:
        raise Refused(f"{name}: digest {digest[:12]} != pin {want[:12]}")
    return digest


def may_write(path: str, lab: str, also: list[str]) -> bool:
    if any(path == p or path.startswith(p) for p in PROTECTED):
        return False
    if path.startswith(f"labs/{lab}/"):
        return True
    return any(path == a or (a.endswith("/") and path.startswith(a)) for a in also)
