\part{The Lifecycle, Phase by Phase}

# Phase 1: Intake and Risk Tiering

**Learning objective.** Run an AI use-case intake that computes the risk tier instead of trusting the declared one, and that reads capabilities from evidence rather than from what the owner typed.

## Why this matters

In the synthetic portfolio used to build this chapter, four of six systems understated their tier. Owners are not lying. They describe intentions ("it only suggests"), while the deployed tool manifest shows what the system can actually do ("it creates HR cases without approval").

## Core concepts

**Four axes; the tier is the maximum.**

| Axis | T1 | T2 | T3 |
|---|---|---|---|
| Declared | as stated | | |
| Capability | read only | writes with human approval | writes without approval, or approval unknown |
| People impact | none | informs a high-risk decision | determines an outcome for a person |
| Composition (Rule of Two) | at most two of: untrusted input, sensitive data, external comms | all three | |

**Unknown answers score worst and keep the intake OPEN.** An incomplete intake can never pass.

**Evidence beats typing.** Reconcile the typed intake with the exported tool manifest. Reconciliation only raises risk: it takes the union of actions and, for an action in both, the riskier approval. Any mismatch reopens P1, because the approver signed the typed answers, not the evidence.

**Outcomes:** PASSED, OPEN, PARKED, REJECTED. Prohibited-practice indicators (for example workplace emotion recognition) reject the intake pending counsel. Regulatory flags (EU AI Act Annex III candidate, Article 50 transparency, DPDP significant data fiduciary) are *routing signals* for counsel, not classifications.

**Joining P1 to P2.** The intake record's sha256 goes into the P2 screen. Any intake change makes the screen STALE.

## Practical demonstration

```python
r = intake.assess(HONEST, manifest_actions=[
    {"name": "create_ticket", "effect": "write", "approval": "none"}])
# -> tier T3, manifest_mismatch True, outcome OPEN
```

## Security, privacy and governance

- Take the manifest export yourself and hash it. An export supplied by the team being assessed is a claim.
- People impact cannot be read from a manifest. It stays self-declared, and challenging it is the reviewer's job.

**Running example.** SYS-06's owner declared T1 ("it only recommends"). The manifest export showed `close_alert` with approval "unknown" and `isolate_host` with a human approval. The computed tier is T3 until the closure action gets a human approval or is removed.

## Enterprise use case

**Portfolio intake workshop (90 minutes).** List every AI system. For each, take the manifest or configuration export, run the intake, and record the typed-versus-evidence delta. Present the systems whose computed tier exceeds the declared one.

## Key takeaways

- The tier is computed as the maximum of four axes, and unknown means worst.
- The intake of record is the evidence-reconciled one.
- Regulatory flags route work to counsel; they do not decide.

## Practical questions

1. An HR assistant reads policies (untrusted wiki pages), reads employee records (sensitive) and can email employees. What is its composition tier, and how would you split it to reduce risk?
2. An owner declares T1, but the manifest shows `create_case` with approval "unknown". What tier results, and why is "unknown approval" treated as autonomous?
3. Write the intake for an AI system you know. Which answers did you have to mark unknown?
4. Why should any manifest mismatch reopen the approval, even when the computed tier does not change?
