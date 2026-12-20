# The Supply Chain of Evidence

**Learning objective.** Govern the repository, CI and build tools that produce release evidence as security controls in their own right.

## Why this matters

Tools that decide what counts as evidence are gates too. When the assembler that rebuilds this framework's monorepo was checked against the source bundles written after it, the one-command build we had been recommending would have **crashed**. A header format it did not recognise was skipped silently, an entire lab came out empty, and an updated threat model would have vanished without a warning.

## Core concepts

**A governed AI repository.** Least-privilege CI (`contents: read`), actions pinned to commit SHAs, `persist-credentials: false`, hash-locked dependencies (`--require-hashes`), a scan for private keys, a fixture-drift check, scheduled mutation testing, and code owners on every gate. Live-model jobs run in a separate workflow on a protected environment, never on pull requests from forks.

**Pin every input to the evidence build.** A source not pinned by sha256 is refused unless the operator explicitly trusts it on first use; the observed digests are written out for review and commit. A digest mismatch is always refused.

**Sources write only where they declare.** A lab's source writes into its own folder plus declared paths. Protected files (the assembler, its manifest, the pins, the tests, CI) are never written by a source, whatever the manifest says.

**Unknown input = stop.** A parser that skips what it does not recognise turns supply-chain drift into silently thinner evidence.

**Evidence = exists and passed.** A cited test must exist at the cited path (R13) *and* have passed in this build (R13g). Resolve "does this test exist?" by parsing the code, not with a regex. The regex version accepted a test mentioned only in a docstring, a function pytest would never collect, and a file that does not parse, and it could not see class-based tests.

**Mutation testing.** Every rule gets a mutant that disables it, and the suite must fail. Five lessons came from survivors:

- Saturated test parameters can mask a mutant.
- Layered controls must be tested in isolation.
- Adding a rule can remove coverage, so re-run every mutant.
- A harness must never run mutants against stale bytecode.
- After any refactor, re-anchor the mutants.

## Practical demonstration

```python
pins.check_source("b.md", b"edited", pins_)        # Refused: digest != pin
# False: exact file only
pins.may_write("tools/registry.yamlx", "x", ["tools/registry.yaml"])
# True; a docstring "def test_x(" is not a test
testref.ref_ok("repo:t::TestK::test_m", root)
```

## Security, privacy and governance

- The pins file and the tool live in the same repository. Code owners plus branch protection plus an independent reviewer close that loop.
- The build runs the code it builds. Feed it only sources from your own project.

**Running example.** SYS-01A's threat model cites MCP tests that live in another part of the repository. The assembler builds every part from pinned sources and runs all the tests, so AT-20 becomes eligible for review only when the cited test exists and passed in that build.

## Enterprise use case

**"Show me how your AI evidence is assembled" (30 minutes).** Where does each piece of release evidence live? Can one command rebuild it, and does it fail on a missing piece? Is every input pinned? Can an input rewrite the rules that judge it? When the tool meets an input it does not understand, does it stop?

## Key takeaways

- The evidence pipeline is part of your supply chain.
- Pin, restrict writes, protect the rules, stop on the unknown.
- Distrust green: mutation testing is how you find tests that cannot fail.

## Practical questions

1. Remove one pin and run `check_source` without trust-on-first-use. What should the operator do next?
2. Find a tool in your own CI that silently skips inputs it doesn't understand. What would make it stop instead?
3. Write a mutant for `may_write` that the current tests would not kill. Then write the test.
4. Why must a skipped test never count as evidence?
