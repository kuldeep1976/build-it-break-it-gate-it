\part{Building Blocks}

# Your First Real API Call

**Learning objective.** Set up a safe lab and make a real model call the way production code should: key from the environment, pinned model, schema-constrained output, bounded retries, a timeout and a cost record.

## Why this matters

Most of this book uses scripted models so that attacks are repeatable. You still need to know what a real call looks like, what fails in practice (rate limits, overload, malformed output) and what it costs. A careless first script can leak a key, run up a bill or silently accept the wrong shape of answer.

## Core concepts

**Lab set-up.**

```
python -m venv .venv && . .venv/bin/activate
pip install anthropic pytest
export ANTHROPIC_API_KEY=...        # spend-limited, project-scoped; never committed
export TRIAGE_MODEL=...             # the exact model ID you evaluated; no default in code
```

Keep keys in the operating-system keychain or an uncommitted `.env` file that `.gitignore` excludes. Set a monthly spend limit on the key. Use a separate key per project, so a leak has a small blast radius and a clear owner.

**Structured output through a tool schema.** Describe the answer as a tool (`record_triage`) with a strict JSON schema: enumerated priorities, a CVE pattern, a length limit. Then check in code that exactly one such call came back. Some newer models reject forcing a named tool, so the example uses `tool_choice: auto`, a system instruction and the "exactly one call" check. Confirm against the current tool-use documentation for your model.

**Retries.** Retry only transient failures (rate limits, overload, timeouts), with exponential backoff and a small maximum. Never retry a contract failure: a wrong-shaped answer is a finding, not noise.

**Cost.** Record input and output tokens for every call. Prices are inputs to your calculation, not constants in your code, so look them up for your model.

## Practical demonstration

`code/aidlc/first_call.py`:

```python
client, model = make_client()        # refuses without ANTHROPIC_API_KEY and TRIAGE_MODEL
r = triage_call(client, model, {"cve_id": "CVE-2099-0001", "cvss": 9.8,
                                "asset_tier": "critical", "description": "Heap overflow."})
r["decision"]   # {'cve_id': ..., 'priority': 'P1', 'rationale': ...}
r["usage"]      # {'input_tokens': ..., 'output_tokens': ...}
```

The tests use a fake client to show the behaviour without a key:

- two overload errors are retried (sleeps of 2 s and 4 s), then the call succeeds;
- five errors exhaust the retries and the error is raised;
- a plain-text answer ("P4 is fine") is rejected.

## Security, privacy and governance

- The real call is only half the control. The policy floor and fail-closed handling of Chapter 5 still decide the outcome.
- Send synthetic data in the lab. Real data needs the P2 screen first (Chapter 12).
- Log the model ID, token counts and request ID, but not the prompt content by default (Chapter 25).

**Running example.** For SYS-01A's first live call, the decision is recorded together with the model ID and the token counts. The rationale is stored separately from the priority: Chapter 5 computes the final priority, and Chapter 17 grades the rationale.

## Enterprise use case

Before approving any team's first integration, check five things: keys in a secret manager, model pinned, output schema enforced, retries bounded, and spend capped. All five take under an hour to set up and prevent the most common incidents.

## Key takeaways

- Keys come from the environment, are spend-limited and belong to one project.
- Pin the model; a schema shapes the answer, and code checks it.
- Retry transient errors only; a wrong shape is a finding.

## Practical questions

1. Make one real call with synthetic data. Record the tokens and compute the cost from current pricing.
2. Change the schema's `enum` to allow `P0`. What should your code do when the model uses it?
3. Why must a malformed answer never be retried until it looks right? Connect this to Chapter 18.
4. Write the `.gitignore` and secret-scanning rule that keep your key out of the repository.
