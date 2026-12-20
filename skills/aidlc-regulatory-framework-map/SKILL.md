---
name: aidlc-regulatory-framework-map
description: "Map AI systems to regulations, standards and frameworks without over-claiming: route intake flags to obligations for counsel (EU AI Act incl. Art 50 transparency and Annex III high-risk, GDPR DPIA, India DPDP, ISO/IEC 42001, NIST AI RMF), record once and cite many times, keep a dated regulatory watch-list from primary sources, and lint framework citations (version stated, ID in a pinned registry, fit-reviewed, no reviewed mismatches, release = NIST MANAGE 1.1, decommissioning = MANAGE 2.4). Use when someone asks 'are we compliant with the AI Act', which AI regulations apply to a system, how ISO 42001 or NIST AI RMF map to their controls, to check control-to-framework mappings, or to prepare an AI regulatory map. For a DPDP implementation programme use dpdp-saas-implementation."
license: Apache-2.0
---

# Regulatory map and framework anchors

## Workflow

1. **Per system, not per organisation.** Start from intake flags (see `aidlc-intake-tiering`). Run `regmap` with the flags; unknown flags are routed to counsel, never treated as "no obligation".
2. **Law vs standard vs framework.** Law decides obligations (EU AI Act, GDPR, DPDP); certifiable standards specify management systems (ISO/IEC 42001); guidance standards explain how (ISO/IEC 42005); frameworks organise outcomes (NIST AI RMF). Certification does not imply legal conformity.
3. **Record once, cite many times.** Map each lifecycle record to the obligations it evidences (for example the P4 inventory → GDPR Art 30, DPDP safeguards, AI Act Art 10 for high-risk, ISO 42001 Annex A data controls).
4. **Watch-list.** Each entry: instrument, provision, date, primary source URL, date checked, next check. Dates move (the EU Digital Omnibus changed AI Act dates); verify before quoting. Search for current dates rather than relying on memory.
5. **Lint citations** with `anchors`: A1 parse, A2 version stated, A3 ID in pinned registry, A4 fit-reviewed, A5 not a reviewed mismatch, A6 not only partial fits, A0 no duplicate reviews. Print the subcategory title beside every ID. Common corrections: release authorisation → MANAGE 1.1; rollback/decommissioning → MANAGE 2.4; tools as components → MAP 4.1.
6. **Roles.** Provider vs deployer under the AI Act changes obligations; fine-tuning or rebranding can change the role. Counsel decides.

## Deliverable

A regulatory map table (system, flags, obligations to confirm, evidencing record, owner, date checked), the watch-list, and anchor-lint findings. State clearly that the map is not legal advice.

## Running the checks

The checks are bundled in `scripts/` (Python 3.11+, standard library only; PyYAML only if you feed YAML).

```bash
python3 scripts/aidlc_check.py list                      # all commands and their input keys
python3 scripts/aidlc_check.py <command> input.json      # prints JSON; '-' reads stdin
```

Worked inputs for this skill's commands are in `assets/examples/`; copy one and edit it rather than writing input from scratch. The checks are deterministic: they decide *whether a record is complete, bound and consistent*. Judgement about whether a design is *right* stays with the people named in the record, so always present the findings with your own explanation, not as a verdict on their own.

Commands used by this skill:
- `regmap`: see `assets/examples/regmap.json`
- `anchors`: see `assets/examples/anchors.json`

## Principles behind every check

- **Unknown means worst.** A missing tier, label, approval or answer is scored as the riskiest value, because that is what an attacker or a data error will exploit. Say this when a result surprises the user.
- **The model proposes, code disposes.** No control may depend on the model behaving well; ask "what happens if the model obeys the attacker?"
- **A claim is not evidence.** A control counts when a test shows what it catches, bound to the version that ships.
- **Synthetic data in examples.** Use the user's real data only if they have said it may be used; never paste client data into examples you keep.

## Source

Based on *Build It, Break It, Gate It: A Practical Guide to Secure AI Development* (Kuldeep Tomar, Apache 2.0), github.com/kuldeep1976/build-it-break-it-gate-it. Framework and regulatory references must be verified against current primary sources before client use; nothing here is legal advice.
