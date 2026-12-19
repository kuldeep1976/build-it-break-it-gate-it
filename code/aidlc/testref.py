# SPDX-License-Identifier: Apache-2.0
"""Chapter 19: one resolver for test references, so R13 (does the cited test exist?) and R13g (did it pass?) agree.

A reference is  repo:<path>::<test>  or  repo:<path>::<TestClass>::<test>
  <path>  a test file, or a directory whose test_*.py files are searched (not recursive), inside the repo root
  <test>  a top-level `def test_*` / `async def test_*` (bare name), or a method of a pytest-collected class
          (class name starting with "Test") cited with its class

Why AST and not a regex (the R13 implementation since S27):
  - a regex `^def test_x\\(` cannot see methods, so class-based tests could never be evidence (S29 exercise 2)
  - a regex also matches text inside strings and docstrings: a file that only *mentions* `def test_x(` in a
    docstring satisfied R13 although pytest would never run such a test (S36 attack, tests/test_s36_testref.py)
A file that does not parse contributes no tests (fail safe: unparseable evidence is no evidence).
"""
from __future__ import annotations

import ast
import pathlib

FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def test_names(source: str) -> set:
    """Names pytest would collect by default from one module: 'test_x' and 'TestC::test_y'."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return set()
    names = set()
    for node in tree.body:
        if isinstance(node, FUNCS) and node.name.startswith("test"):
            names.add(node.name)
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            if any(isinstance(b, FUNCS) and b.name == "__init__" for b in node.body):
                continue                                   # pytest does not collect classes with __init__
            names |= {f"{node.name}::{b.name}" for b in node.body if isinstance(b, FUNCS) and b.name.startswith("test")}
    return names


def split_ref(ref: str) -> tuple[str, str] | None:
    """'repo:<path>::<name>' -> (path, name) with name 'test' or 'Class::test'; None if malformed."""
    if not ref.startswith("repo:") or "::" not in ref[5:]:
        return None
    path, name = ref[5:].split("::", 1)
    if not path or name.count("::") > 1 or not name.split("::")[-1]:
        return None
    return path, name


def ref_ok(ref: str, root: pathlib.Path) -> bool:
    """R13 with class support: the cited test exists at the cited path inside root (no escaping the root)."""
    parts = split_ref(ref)
    if parts is None:
        return False
    path, name = parts
    root = root.resolve()
    target = (root / path).resolve()
    if root not in target.parents and target != root:
        return False
    files = [target] if target.is_file() else sorted(target.glob("test_*.py")) if target.is_dir() else []
    return any(name in test_names(f.read_text()) for f in files)
