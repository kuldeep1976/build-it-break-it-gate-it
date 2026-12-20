# The Supply Chain of Evidence

**Learning objective.** Govern the repository, CI pipeline and build tools that produce release evidence as security controls in their own right: pin every input, restrict what each input may write, protect the rules that judge evidence, stop on anything unknown, count a test only if it exists and passed, and use mutation testing to find tests that cannot fail. By the end of the chapter you should be able to ask "how is your AI evidence assembled?" and find the weak link in 30 minutes.

**Before you start.** Read Chapters 19 (evidence chain of custody) and 20 (tests as evidence). Familiarity with CI pipelines (GitHub Actions or similar) helps. Everything runs offline.

**What you will build.** Source pinning that refuses unpinned or changed inputs (with an explicit trust-on-first-use option), a write guard that keeps sources out of protected files, a test-reference resolver that parses code rather than matching text (so a docstring mentioning a test is not a test), and a mutant that removes one protection, plus the test that kills it.

::: roadmap
**Level:** intermediate to advanced · **Time:** about 40 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapters 19 and 20.

1. Why the evidence pipeline is part of your supply chain
2. A governed AI repository and CI
3. Pin every input to the evidence build
4. Sources write only where they declare
5. Unknown input means stop
6. Evidence means "exists and passed"
7. Mutation testing: distrust green
8. Hands-on: pins, writes, test references, a mutant
:::

::: keyterms
- **Evidence pipeline**: the repository, CI jobs and tools that produce release evidence.
- **Pin**: a recorded SHA-256 of an input; a mismatch is refused.
- **Trust on first use (TOFU)**: accepting an unpinned input once, explicitly, and recording its digest for review.
- **Protected path**: a file no source may write (the tools, their pins, their tests, CI).
- **Test reference**: a citation of a test by path and name, used as evidence.
- **AST**: abstract syntax tree; parsing code to find real definitions rather than text.
- **Mutant**: a deliberately broken copy of a rule; a good test suite fails on it.
- **Surviving mutant**: a mutant the tests do not catch, revealing a gap.
:::

::: realworld
**A popular AI library, poisoned through its own pipeline.** In early December 2024, versions 8.3.41 and 8.3.42 of `ultralytics`, a widely used Python library for the YOLO computer-vision models, were published to PyPI with code that downloaded and ran the XMRig cryptocurrency miner. Wiz traced the first round to the project's GitHub Actions: on 4 December an account opened pull requests whose crafted **branch names** were inserted unsanitised into a workflow script, letting the attacker run commands in CI. PyPI's own analysis found that the first malicious releases were published *through the project's legitimate workflow* (the attack targeted the GitHub Actions cache used during the build), and that later versions (8.3.45 and 8.3.46) were published with a leftover PyPI API token that had never been revoked. Trusted Publishing did not prevent the first round, but its provenance attestations made the attack auditable: the second round had no matching source activity or attestations. PyPI's recommendations: audit workflows for insecure patterns, pin dependencies with checksums, use short-lived publishing credentials, and revoke unused tokens.

The build pipeline itself was the attack surface. If your release evidence comes out of a pipeline, that pipeline is part of what you must secure.

*Sources: PyPI blog, "Supply-chain attack analysis: Ultralytics", 11 December 2024 (blog.pypi.org); Wiz, "Ultralytics AI Library Hacked via GitHub for Cryptomining", 9 December 2024 (wiz.io/blog). Checked 20 December 2026.*
:::

## Why this matters

Everything in Chapters 16–22 rests on evidence: evaluation reports, test results, threat-model lint output, readiness decisions. **The tools that decide what counts as evidence are gates too.** If they can be fed altered inputs, rewritten by those inputs, or fooled into counting tests that never ran, every gate downstream is checking fiction.

This is not hypothetical. When the assembler that rebuilds this book's companion monorepo was checked against the lab bundles written after it, the one-command build that had been recommended for weeks would have **crashed**. Worse, before the crash: a header format it did not recognise was **skipped silently**, an entire lab came out **empty**, and an updated threat model would have **vanished without a warning**. The tool was doing its best with inputs it did not understand, and its best was thinner evidence that still looked complete.

## Core concepts

### A governed AI repository

| Control | Why |
|---|---|
| Least-privilege CI tokens (`contents: read` by default) | A compromised job cannot push or publish |
| Actions pinned to full commit SHAs | Tags can be moved to malicious code |
| `persist-credentials: false` on checkout | Later steps cannot reuse the token |
| Hash-locked dependencies (`pip install --require-hashes`) | A changed package is refused |
| No untrusted input in shell commands (branch names, titles, bodies) | The Ultralytics injection path |
| No shared caches between trusted and untrusted workflows | Cache poisoning |
| Short-lived publishing credentials; unused tokens revoked | The Ultralytics second round |
| Private-key scan, fixture-drift check, scheduled mutation testing | Leaks, drift and tests that cannot fail |
| Code owners on every gate and its configuration | Rules change only with review |
| Live-model jobs in a separate workflow, protected environment, never on fork pull requests | Keys never meet untrusted code (Chapter 33) |

### Pin every input to the evidence build

Every source the build consumes (lab bundles, datasets, fixtures, configuration) is pinned by SHA-256 in a pins file:

- a source **not pinned** is refused, unless the operator explicitly trusts it on first use; the observed digests are then written out for review and commit;
- a **digest mismatch** is always refused, with or without TOFU;
- the pins file is itself protected (below), so a source cannot pin itself.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[hl] (src) at (0,0) {Source bundle\\\tiny untrusted input};
  \node[ok] (pin) at (3.2,0) {Pin check\\\tiny sha256 = pin?};
  \node[ok] (wr) at (6.4,0) {Write guard\\\tiny declared paths only};
  \node[ok] (par) at (9.6,0) {Parser\\\tiny unknown = stop};
  \node[dk] (ev) at (12.4,0) {Evidence\\\tiny exists + passed};
  \draw[ar] (src) -- (pin); \draw[ar] (pin) -- (wr); \draw[ar] (wr) -- (par); \draw[ar] (par) -- (ev);
  \node[hl,text width=10cm] (no) at (6.4,-1.5) {Refuse: unpinned or changed; writes into protected files; unrecognised format; test that does not exist or did not pass};
  \foreach \n in {pin,wr,par,ev}{\draw[dar] (\n.south) -- (\n.south|-no.north);}
  \node[bx,text width=3.6cm] (prot) at (6.4,1.4) {Protected: tools, manifest, pins, tool tests, CI};
  \draw[dar] (prot) -- (wr);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the evidence build. An untrusted source bundle passes a pin check (its SHA-256 must equal the pin), a write guard (it may write only to declared paths, never to protected files: the tools, manifest, pins, tool tests and CI), and a parser that stops on anything unknown. Only then does evidence count, and only if each cited test exists and passed. Any failure is refused.
:::

### Sources write only where they declare

A lab's source writes into **its own folder** plus any paths it declares. **Protected files** (the assembler, its manifest, the pins, the assembler's tests, CI configuration, the Makefile, requirements) are never written by a source, whatever its manifest says. Path checks must be exact: a declared path `tools/registry.yaml` must not let a source write `tools/registry.yamlx`.

### Unknown input means stop

A parser that skips what it does not recognise turns supply-chain drift into **silently thinner evidence**. Every tool that decides what counts as evidence should **refuse** on an unrecognised format, header or field, with a message saying what it did not understand. A crash at build time is far cheaper than a release approved on half the evidence.

### Evidence means "exists and passed"

A test cited as evidence (Chapter 20's R3) must:

- **exist** at the cited path (R13), and
- **have passed in this build** (R13g).

Resolve "does this test exist?" by **parsing the code** (the AST), not with a regular expression. The regex version of R13 accepted:

- a test mentioned only in a **docstring** (`"""Example: def test_floor_blocks_p4(): ..."""`);
- a function pytest would never collect;
- a file that does not even parse;

and it could not see **class-based tests** at all. The AST resolver finds exactly what pytest would collect, treats an unparseable file as containing no tests (fail safe), and refuses paths that escape the repository root.

A **skipped** test never counts as evidence: it checked nothing, and counting it would reward breaking the test environment.

### Mutation testing: distrust green

A green test suite shows that tests pass; it does not show they would fail if the rule broke. **Mutation testing** does: for every rule, create a mutant that disables it, and check that the suite fails. A surviving mutant is a rule no test protects.

Five lessons came from survivors during the journey behind this book:

- **Saturated test parameters can mask a mutant**: a test whose inputs trip three rules at once cannot tell you if one was removed.
- **Layered controls must be tested in isolation**: if two controls stop the same attack, a test of the pair passes when either is removed.
- **Adding a rule can remove coverage**: a new rule that fires first can stop an older rule's test from reaching it, so re-run every mutant after changes.
- **A harness must never run mutants against stale bytecode**: clear caches, or the "mutant" is the original code.
- **After any refactor, re-anchor the mutants**: line-based mutants silently stop applying.

::: tryit
Pick one check in your own CI (a linter, a policy check, a test-coverage gate). Ask: if I deleted the most important line of that check, which test would fail? If you cannot name one, you have found a surviving mutant without running anything.
:::

## Practical demonstration

### Step 1: Pins

```python
from solutions import ch31
ch31.q1_pins()
# {'pinned_ok': 'accepted:563ac10e', 'edited': 'refused: digest 2168cd9ebebb != pin 563ac10e7bf3',
#  'unpinned': 'refused: unpinned', 'tofu': 'accepted:563ac10e'}
```

### Step 2: The write guard

```python
ch31.q3_writes()
# {'own_lab': True, 'declared_extra': True, 'ci_workflow': False,
#  'the_pins_file': False, 'prefix_trick': False}
```

Even a source that declares `.github/` or `tools/` cannot write CI configuration or the pins file, and declaring `tools/registry.yaml` does not allow `tools/registry.yamlx`.

### Step 3: Kill a mutant

```python
ch31.q3_mutant_killed_by(ch31.ci_is_protected)
# True
```

The mutant drops `.github/` from the protected list. Without a test that asserts CI files can never be written, it would survive; `ci_is_protected` kills it.

### Step 4: What counts as a test

```python
ch31.q4_testref()
# {'top_level': True, 'method': True, 'docstring_only': False,
#  'unparseable': False, 'escape_root': False}
```

### The guards, annotated

From `code/aidlc/pins.py` and `code/aidlc/testref.py`.

```python
PROTECTED = ("tools/assemble.py", "tools/assembly.yaml", "tools/source_pins.yaml",
             "tools/tests/", ".github/", "Makefile", "requirements")           # (1)

def check_source(name: str, data: bytes, pins: dict, tofu: bool = False) -> str:
    digest = hashlib.sha256(data).hexdigest()
    want = pins.get(name)
    if want is None and not tofu:                                              # (2)
        raise Refused(f"{name}: unpinned")
    if want is not None and want != digest:                                    # (3)
        raise Refused(f"{name}: digest {digest[:12]} != pin {want[:12]}")
    return digest

def may_write(path: str, lab: str, also: list[str]) -> bool:
    if any(path == p or path.startswith(p) for p in PROTECTED):                # (4)
        return False
    if path.startswith(f"labs/{lab}/"):
        return True
    return any(path == a or (a.endswith("/") and path.startswith(a)) for a in also)  # (5)

def test_names(source: str) -> set:
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return set()                                                           # (6)
    names = set()
    for node in tree.body:
        if isinstance(node, FUNCS) and node.name.startswith("test"):
            names.add(node.name)
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            if any(isinstance(b, FUNCS) and b.name == "__init__" for b in node.body):
                continue                                                       # (7)
            names |= {f"{node.name}::{b.name}" for b in node.body
                      if isinstance(b, FUNCS) and b.name.startswith("test")}
    return names
```

1. The files that decide what counts as evidence, including the guard's own tests and CI.
2. Unpinned is refused unless trust-on-first-use is explicitly requested.
3. A mismatch is refused in every mode.
4. Protected paths are checked first, so no declaration can override them.
5. A declared path matches exactly, or as a directory prefix only if it ends in `/`: no prefix tricks.
6. A file that does not parse contributes no tests: unparseable evidence is no evidence.
7. Only what pytest collects counts: top-level `test*` functions and `test*` methods of `Test*` classes without `__init__`. Text in strings and docstrings is invisible to the AST.

::: troubleshoot
- **Everything is refused as unpinned after a fresh clone**: the pins file is missing or not committed; never "fix" this by turning TOFU on permanently.
- **A real class-based test is not found**: check the class name starts with `Test` and has no `__init__`, or pytest would not collect it either.
- **A mutant survives that you expected to die**: check for saturated test inputs, layered controls tested together, or stale bytecode.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Unpinned inputs to the evidence build | Altered inputs produce altered evidence | Pin by SHA-256; TOFU only explicitly |
| Tools that skip unknown input | Silently thinner evidence | Unknown input means stop |
| Sources able to write anywhere | An input rewrites the rules that judge it | Declared paths only; protected files |
| Regex "does this test exist?" | Docstrings count; class tests do not | Parse the AST |
| Counting skipped tests as evidence | Rewards breaking the environment | Exists and passed |
| Untrusted text in CI shell commands | The Ultralytics injection | Treat branch names and titles as data |
| Leftover long-lived publishing tokens | The Ultralytics second round | Short-lived credentials; revoke unused tokens |
| Trusting a green suite | Tests may be unable to fail | Mutation testing, scheduled |

## Security, privacy and governance

- **The pins file and the tool live in the same repository.** Code owners, branch protection and an independent reviewer close that loop.
- **The build runs the code it builds.** Feed it only sources from your own project, and run it with least privilege.
- **Provenance.** SLSA provenance and Sigstore attestations make build outputs auditable, as Trusted Publishing did for PyPI in the Ultralytics case (Chapter 19).
- **Frameworks.** OWASP LLM04 (supply chain) and ASI04 (agentic supply chain); NIST SP 800-218 (Secure Software Development Framework) and its AI profile; SLSA build levels.

**Running example.** SYS-01A's threat model cites MCP tests that live in another part of the repository. The assembler builds every part from pinned sources and runs all the tests, so threat AT-20 becomes eligible for review only when the cited test exists (by AST) and passed in that build. When a new lab bundle arrived with a header format the assembler did not know, the build stopped with a message naming the header, instead of producing an empty lab.

::: foryou
**CISO or DPO:** treat the evidence pipeline as a supply chain: ask how inputs are pinned, who can change the rules, and whether tools stop on the unknown. **Security architect:** set CI standards (pinned actions, least-privilege tokens, no untrusted input in shells, short-lived publishing) for every AI repository. **Engineer:** parse, don't grep; refuse unknown input; add a mutant for every rule you write. **Auditor:** ask for the pins file and its history, a mutation-testing report, and evidence that a cited test passed in the release build.
:::

## Enterprise use case

**"Show me how your AI evidence is assembled" (30 minutes).** Ask five questions:

1. Where does each piece of release evidence live?
2. Can one command rebuild it, and does it fail on a missing piece?
3. Is every input pinned?
4. Can an input rewrite the rules that judge it?
5. When the tool meets an input it does not understand, does it stop?

Then pick one rule in the pipeline and ask which test would fail if it were deleted. The answer to that last question is the best single indicator of whether the evidence can be trusted.

## Key takeaways

- The evidence pipeline is part of your supply chain; its tools are gates.
- Pin every input; refuse mismatches; TOFU only explicitly and reviewed.
- Sources write only where they declare; the rules that judge evidence are protected.
- Unknown input means stop; a crash beats silently thinner evidence.
- A test counts only if it exists (by AST) and passed in this build; skipped is not passed.
- Distrust green: mutation testing finds tests that cannot fail.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch31.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Remove one pin and run `check_source` without trust-on-first-use. What should the operator do next?
2. **[P, 20 min]** Find a tool in your own CI that silently skips inputs it does not understand. What would make it stop instead?
3. **[E, 15 min]** Write a mutant for `may_write` that the current tests would not kill. Then write the test that kills it.
4. **[C, 5 min]** Why must a skipped test never count as evidence?
5. **[E, 10 min]** Show that a docstring mentioning a test, an unparseable file and a path outside the root are all rejected by `ref_ok`.
6. **[D, 15 min]** Review one CI workflow you own against the Ultralytics lessons: untrusted input in shell commands, shared caches and long-lived tokens.

## Further reading

_All links checked on 20 December 2026._

- PyPI blog, "Supply-chain attack analysis: Ultralytics", 11 December 2024 (blog.pypi.org).
- Wiz, "Ultralytics AI Library Hacked via GitHub for Cryptomining", 9 December 2024 (wiz.io/blog).
- GitHub Docs, *Security hardening for GitHub Actions* (docs.github.com).
- SLSA, *Supply-chain Levels for Software Artifacts* (slsa.dev); NIST SP 800-218, *SSDF* (csrc.nist.gov).
- Jia and Harman, "An Analysis and Survey of the Development of Mutation Testing", *IEEE TSE*, 2011.
