# Phase 10: Continuous Improvement and Lifecycle Governance

**Learning objective.** Keep a deployed AI system safe as it changes: change triggers that force re-testing, drift detection, review schedules, and a clean decommissioning path.

## Why this matters

AI systems change even when nobody edits them. Providers ship new model versions, input mixes shift, documents change, and new tools get connected. Release is not the end of the lifecycle; it is the start of the longest phase.

## Core concepts

**Change triggers.** Every change type maps to the records it invalidates:

| Change | Re-run |
|---|---|
| Model version | Evaluation (P6), red team (P7), release profile (P8) |
| Prompt version | Evaluation, release profile |
| New tool | Intake (P1), identity grants (P3), threat model, release profile |
| New data store | P2 screen, P4 inventory |
| Guardrail change | Guardrail register, evaluation |

An unclassified change re-runs everything. That makes classifying changes worth the effort.

**Drift.** Compare the distribution of inputs and decisions over time. The population stability index (PSI) is a simple measure: below 0.1 is stable, 0.1–0.25 is watch, above 0.25 is investigate (common rules of thumb). Drift is a reason to re-evaluate, not a verdict.

**Review schedule.** Each system has a next-review date by tier (for example annual at T1, semi-annual at T2, quarterly at T3). Overdue reviews are findings in the governance report (Chapter 30).

**Feedback loops.** Analyst overrides, user reports and incident reviews feed new golden-set cases (Chapter 16) and red-team cases (Chapter 21). Never feed production data into evaluation sets without the P4 approval for real data.

**Decommissioning** is a phase, not a deletion:

1. Disable the entry point.
2. Revoke credentials and grants.
3. Remove the system from tool manifests and MCP pins.
4. Purge its stores, with an empty residual check.
5. Archive the audit trail and evidence.
6. Update the AI register.

## Practical demonstration

```python
rerun_required(["model_version"])     # ['p6.tep_decision', 'p7.red_team_report', 'p8.release_profile']
psi({"P1": 10, "P2": 30, "P4": 60}, {"P1": 40, "P2": 30, "P4": 30})   # 'investigate' level
overdue_reviews({"SYS-01A": 100, "SYS-02": 300}, today=200)           # ['SYS-01A']
```

## Security, privacy and governance

- Auto-upgrading model aliases ("latest") bypass every trigger. Pin versions.
- ISO/IEC 42001 expects continual improvement and management review of the AI management system; this phase produces its inputs.

**Running example.** The provider announces a new model version for SYS-01A. The trigger table requires a fresh evaluation (with attested evidence), a red-team re-run and a new release profile. The old version remains pinned until the new release passes.

## Enterprise use case

Run a quarterly AI lifecycle review: changes since the last review and the records they triggered, drift levels, overdue reviews, incidents, new red-team findings, and systems to decommission.

## Key takeaways

- Every change type maps to the records it invalidates.
- Drift triggers re-evaluation.
- Decommissioning revokes, purges and records.

## Practical questions

1. Add "new MCP server" to the trigger table. Which records does it invalidate?
2. Compute PSI for a decision mix you know at two points in time.
3. Set review intervals per tier for your organisation and justify them.
4. Write the decommissioning checklist for SYS-02, including its answer cache.
