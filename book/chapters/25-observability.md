# Observability in Practice

**Learning objective.** Instrument an AI system so that every decision can be traced, its cost attributed and its behaviour monitored, without turning your logs into a second copy of sensitive data.

## Why this matters

When an agent does something surprising, you need to answer three questions: which model saw what, which tool calls ran, and who approved them. Monitoring (Chapter 24) also needs signals: rates, latencies, token usage, denials. Traces provide both, as long as they are designed with privacy in mind.

## Core concepts

**Spans.** A run is a tree of spans: the agent run; each model call; each tool call; each approval. OpenTelemetry is the common standard, and its generative-AI semantic conventions define attribute names such as `gen_ai.request.model` and `gen_ai.usage.input_tokens`. Check the current conventions, as they are still evolving.

**What to record.**

| Record | Example | Notes |
|---|---|---|
| Identity | agent ID, user subject, run ID | Attribution |
| Model | exact model ID, token counts, latency | Cost and drift |
| Decisions | hook that allowed or denied, floor value, approver | Audit |
| Content | **hash and length by default** | Full prompts only in a restricted, short-retention store, if at all |

**Content is personal data.** Prompts and completions contain whatever users and documents contained. Capture content only where you need it, for the shortest time, with access control. Logs are a P4 store (Chapter 14).

**Cost attribution.** Sum tokens by run, agent, tenant and feature. Spikes are both a budget problem and a security signal (a loop, or an injection causing long outputs).

**From traces to monitors.** Denial rates by hook, escalation rates, the share of P1 decisions, and token use per run become the banded metrics of Chapter 24. The denominators still come from the system of record, not from the traces.

## Practical demonstration

```python
with tracer.span("agent.run", run_id="r1"):
    with tracer.span("gen_ai.chat") as s:
        tracer.model_call(s, "pinned-model", prompt, completion, 1000, 50)
tracer.spans[0]["attrs"]["prompt"]      # {'sha256': '...', 'chars': 27}: no content by default
cost_by_run(tracer.spans, 3.0, 15.0)    # 0.00375 (example prices)
```

## Security, privacy and governance

- Never log credentials or tokens; use IDs (Chapter 7).
- Traces are evidence: protect their integrity and retention like the audit log.
- Exporting traces to a vendor is a data transfer that needs P2 and P4 review.

**Running example.** SYS-06 traces each recommendation with alert ID, technique ID, the hooks that fired and the analyst's decision, with no alert text. The weekly review compares the recommendation-acceptance rate against its band.

## Enterprise use case

Ask for one trace of a real AI decision, end to end. Can you see the model version, the tool calls, the approver and the cost, and nothing you would not want a broad audience to read?

## Key takeaways

- Trace every model call, tool call and approval; attribute every token.
- Record content as hash and length by default.
- Traces feed monitors; the system of record still provides the denominators.

## Practical questions

1. List the attributes you would put on a tool-call span for SYS-01A.
2. Where would full prompts be stored if an investigation needs them, and for how long?
3. Token use per run doubled overnight. Give two security explanations and one benign one.
4. Which trace fields could become personal data?
