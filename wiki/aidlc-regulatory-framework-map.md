# Regulatory and framework map

**Skill:** [`skills/aidlc-regulatory-framework-map`](../skills/aidlc-regulatory-framework-map/SKILL.md) ·
**Book:** Chapters 28 (regulations and standards), 29 (framework anchors)

## What it does

Maps an AI system to the laws, standards and frameworks that may apply, **without over-claiming**. It routes the
system's intake flags to obligations that counsel should confirm (EU AI Act including Article 50 transparency and
Annex III high-risk, GDPR DPIA, India's DPDP Act, ISO/IEC 42001, NIST AI RMF), keeps a dated watch-list from
primary sources, and lints the framework citations in your records.

**This map is not legal advice.** It tells you what to ask counsel, not what the answer is.

## Use it when

- someone asks "are we compliant with the AI Act?" or which AI regulations apply to a system
- you need to show how ISO/IEC 42001 or NIST AI RMF map to your controls
- control-to-framework mappings need checking
- you are preparing a regulatory map for a system

## Key ideas

- **Per system, not per organisation.** Start from that system's intake flags. Unknown flags go to counsel; they
  never mean "no obligation".
- **Law, standard and framework are different.** Law decides obligations; certifiable standards specify management
  systems; frameworks organise outcomes. Certification does not imply legal conformity.
- **Record once, cite many times.** One lifecycle record can evidence several obligations.
- **Dates move.** Every watch-list entry has a primary source, the date checked and the next check date.
- **Roles matter.** Provider or deployer under the AI Act changes obligations; fine-tuning or rebranding can change
  the role.

## The checks

| Command | Input | Output |
|---|---|---|
| `regmap` | intake flags | obligations to confirm; unknown flags marked for counsel |
| `anchors` | the records' framework citations, a pinned registry, fit reviews | findings A0–A6 |

Anchor rules: A1 parses, A2 states a framework version, A3 ID is in the pinned registry, A4 fit-reviewed, A5 not a
reviewed mismatch, A6 not only partial fits, A0 no duplicate reviews. Common corrections: release authorisation →
NIST MANAGE 1.1; rollback and decommissioning → MANAGE 2.4; tools as components → MAP 4.1.

**Worked example output:**

```json
// regmap (excerpt)
["EU AI Act Art 50", "transparency notice to people interacting with or exposed to the AI"]
["GDPR Art 35", "DPIA where processing is likely high risk"]
["UNKNOWN FLAG", "'biometric_in_store' has no route: send to counsel"]

// anchors
"A2 release_profile: 'NIST MANAGE 2.4' states no framework version"
"A5 release_profile: cites MANAGE 2.4, reviewed as a mismatch"
```

## Deliverable

A regulatory map table (system, flags, obligations to confirm, evidencing record, owner, date checked), the
watch-list, and anchor-lint findings, clearly marked as not legal advice.

[← Back to overview](Home.md)
