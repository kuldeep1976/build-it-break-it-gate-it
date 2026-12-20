# SPDX-License-Identifier: Apache-2.0
"""Chapter 31 solutions: Q1 (unpinned and mismatched sources), Q3 (protected paths and a mutant), Q4 (a docstring is
not a test; a file that does not parse contributes no tests)."""
from __future__ import annotations

import hashlib
import pathlib
import tempfile

from aidlc import pins, testref


def q1_pins() -> dict:
    data = b"lab bundle v1"
    pinned = {"a.md": hashlib.sha256(data).hexdigest()}
    out = {}
    for label, call in (("pinned_ok", lambda: pins.check_source("a.md", data, pinned)),
                        ("edited", lambda: pins.check_source("a.md", b"lab bundle v1 + edit", pinned)),
                        ("unpinned", lambda: pins.check_source("b.md", data, pinned)),
                        ("tofu", lambda: pins.check_source("b.md", data, pinned, tofu=True))):
        try:
            out[label] = "accepted:" + call()[:8]
        except pins.Refused as e:
            out[label] = f"refused: {str(e).split(':')[1].strip()}"
    return out


def q3_writes() -> dict:
    cases = {"own_lab": ("labs/s36/notes.md", "s36", []),
             "declared_extra": ("docs/s36.md", "s36", ["docs/"]),
             "ci_workflow": (".github/workflows/ci.yml", "s36", [".github/"]),
             "the_pins_file": ("tools/source_pins.yaml", "s36", ["tools/"]),
             "prefix_trick": ("tools/registry.yamlx", "s36", ["tools/registry.yaml"])}
    return {k: pins.may_write(*v) for k, v in cases.items()}


def mutant_may_write(path: str, lab: str, also: list[str]) -> bool:
    """A mutant that forgets .github/: no current test asserts CI files are protected unless one is added."""
    protected = tuple(p for p in pins.PROTECTED if p != ".github/")
    if any(path == p or path.startswith(p) for p in protected):
        return False
    if path.startswith(f"labs/{lab}/"):
        return True
    return any(path == a or (a.endswith("/") and path.startswith(a)) for a in also)


def q3_mutant_killed_by(test) -> bool:
    """True if the given test function fails on the mutant (the mutant is 'killed')."""
    try:
        test(mutant_may_write)
        return False
    except AssertionError:
        return True


def ci_is_protected(fn) -> None:
    assert fn(".github/workflows/ci.yml", "s36", [".github/"]) is False


def q4_testref() -> dict:
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        (root / "test_real.py").write_text("def test_floor():\n    assert True\n\n"
                                           "class TestEdge:\n    def test_unknown_tier(self):\n        pass\n")
        (root / "test_fake.py").write_text('"""Example: def test_floor_blocks_p4(): ..."""\n')
        (root / "test_broken.py").write_text("def test_x(:\n")
        refs = {"top_level": "repo:test_real.py::test_floor", "method": "repo:test_real.py::TestEdge::test_unknown_tier",
                "docstring_only": "repo:test_fake.py::test_floor_blocks_p4", "unparseable": "repo:test_broken.py::test_x",
                "escape_root": "repo:../etc/test_x.py::test_x"}
        return {k: testref.ref_ok(v, root) for k, v in refs.items()}
