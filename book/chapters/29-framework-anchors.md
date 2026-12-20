# Framework Anchors: NIST AI RMF and the SI RMF 2.0 Draft

**Learning objective.** Treat every framework citation as a claim that a linter can check, and read a framework revision from its primary text.

## Why this matters

In December 2026 NIST published the initial public draft "SI RMF 2.0" (NIST SP 2400-101 ipd). It keeps the four functions (Govern, Map, Measure, Manage) and all 72 subcategory IDs, now with short titles. Checking this framework's anchors against those titles found a defect older than the draft: since the release-readiness chapter was first written, the release profile had been anchored on **MANAGE 2.4, which is decommissioning**. Release authorisation is **MANAGE 1.1, "Authorizing the system"**.

## Core concepts

**Same ID ≠ same outcome.** NIST kept the IDs so crosswalks still resolve, but resolving is not being correct. There are two failure modes: a wrong ID from day one (caught by printing the title beside every anchor), and a right ID whose content moved (caught by stating the version on every citation).

**What the draft says (primary text, read December 2026; paraphrased):**

- eight trustworthiness characteristics, adding "Accurate, with Systematic Error Managed";
- five lifecycle stages with continuous TEVV;
- override tracking measured under MEASURE 3.3;
- agentic AI mentioned only twice (scope constraints, logging, permission controls);
- comments due 8 February 2027.

**The anchor lint (rules A0–A6).** The registry and review are lists (so a duplicate cannot silently overwrite). An anchor parses as `NIST <version> <FUNCTION n.m>`, the version is stated, the ID is in a pinned registry, every pair is fit-reviewed, a reviewed mismatch may not be cited, and an artefact anchored only on partials has no primary home.

**Corrections the lint produced (proposed):** release profile → MANAGE 1.1; rollback plan → MANAGE 2.4; guardrail register → MAP 4.2 (a registry of internal risk controls); agent identity grants → MAP 4.1 (tools are components), not GOVERN 6.1 (third-party risk).

## Practical demonstration

```python
anchors.lint({"release_profile": ["NIST MANAGE 2.4"]}, REG, REV)
# A2 no version; A5 cites MANAGE 2.4, reviewed as a mismatch
```

The IDs and verdicts in the companion code are illustrative. Pin your own registry from the source you cite.

## Security, privacy and governance

- Control mappings are audit evidence (ISO/IEC 42001 documented information). Wrong mappings tend to surface late, as nonconformities.
- Until 2.0 is final, cite "NIST AI RMF 1.0 <ID>" with the version stated.
- Report the framework's rename and its executive-order attribution factually, without taking a position.

**Running example.** SYS-01A's release profile record now cites "NIST AI RMF 1.0 MANAGE 1.1" and its rollback plan "NIST AI RMF 1.0 MANAGE 2.4". The anchor lint runs in CI and fails any citation without a version.

## Enterprise use case

**"Is your AI governance citing the framework you think it is?" (30 minutes).** List every RMF citation, check the version is stated, print the title beside each, mark it fits, partial or mismatch, then check which agent outcomes (tools and permissions, unapproved actions, re-authorisation, credential revocation, action attribution) anything covers.

## Key takeaways

- Pin the IDs, print the titles, enforce the judgement in code.
- Release = MANAGE 1.1; decommissioning = MANAGE 2.4.
- The draft leaves agents to you. Your agent controls are your comment.

## Practical questions

1. Take one policy that cites "NIST AI RMF" and list each citation with its title. How many state a version?
2. Why is a version-less citation a finding when the IDs did not change?
3. Name three agent outcomes you would propose adding to existing subcategories, and which subcategory each fits.
4. Draft a two-sentence board message on what the 2.0 draft means this quarter.
