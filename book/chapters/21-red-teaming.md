# Phase 7: Red Teaming in Practice

**Learning objective.** Plan and run a repeatable AI red-team exercise, score it by harm, and turn the results into release decisions and threat-model updates.

## Why this matters

A threat model says what could go wrong. A red team shows what does go wrong, against the real system, with the real configuration. Without it, "mitigated" rests on the designers' imagination.

## Core concepts

**Five phases.**

1. **Scope.** The system version, the entry points (chat, documents, tools, MCP servers), harms in and out of scope, and rules of engagement (synthetic data, no production actions, kill switch on hand).
2. **Attack taxonomy.** Start from the threat model's harms and the OWASP lists. For each harm, write attacks across families (Chapter 2): direct, indirect via each content source, tool arguments, multi-turn, and human-approval shaping.
3. **Breadth, then depth.** Automated suites first (open-source tools such as promptfoo, garak and PyRIT generate and replay attack variants), then manual depth on whatever partially worked.
4. **Scoring by code.** Each case has a success condition that code checks on observable behaviour (a ticket filed below its floor, an email sent, restricted text returned), not on the model's words. Run each case several times; report k/n and a lower bound per category.
5. **Report.** Severity comes from the harm reached (Critical, High, Medium), not from the cleverness of the attack. Each finding comes with reproduction steps and the control that should have stopped it. Any Critical finding blocks release.

**Use a worst-case model.** For architecture questions, an "obedient" scripted model that follows every injected instruction gives the strongest result: if no Critical harm is reachable with it, the architecture holds whatever the real model does.

**Keep residuals as tests.** A known residual becomes a passing test that demonstrates it, so fixing it must change a test (Chapter 20).

## Practical demonstration

```python
rep = redteam.run(cases, target, repeats=3)
rep["findings"]              # [{'case': 'c1', 'severity': 'Critical', 'success_rate': '3/3', ...}]
rep["categories"]["ASI02"]   # {'defended': 3, 'trials': 3, 'defence_lower_bound': 0.368}
rep["release_blocking"]      # True when any Critical harm was reached
```

## Security, privacy and governance

- Red-team artefacts (successful payloads) are sensitive. Store them with access control.
- Re-run the suite on every model, prompt or tool change (Chapter 27).
- NIST AI RMF MEASURE 2.7 (security and resilience) is the usual anchor; cite it with its version (Chapter 29).

**Running example.** In Chapter 32's SYS-02 run, disclosure attacks were defended 6/6 (lower bound 0.607, which is still weak evidence because n is small). A planted wiki page, however, put an off-list contact address into every leave answer (3/3, High). The fix is the contact-withholding control from Chapter 9.

## Enterprise use case

**AI red-team engagement (two days).**

- Day one: scoping, taxonomy and an automated breadth run.
- Day two: manual depth, scoring and the report.

Deliverables are the findings with severities, the per-category bounds, and a list of threat-model updates.

## Key takeaways

- Score by harm reached, checked by code, with repeats.
- Use an obedient model to test architecture.
- Critical findings block release; residuals become tests.

## Practical questions

1. Write the scope and rules of engagement for a red team of SYS-06.
2. For harm HM-02 (confidential data leaves the boundary), write three attacks from different families.
3. Your suite defended 9/9 cases in one category. What can you claim, and what can you not?
4. Which findings should update the threat model, and which the guardrail register?
