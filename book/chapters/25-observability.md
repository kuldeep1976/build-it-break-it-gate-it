# Observability in Practice

**Learning objective.** Instrument an AI system so that every decision can be traced, its cost attributed and its behaviour monitored, without turning your logs into a second copy of sensitive data. By the end of the chapter you should be able to read one end-to-end trace of an agent run and answer: which model saw what, which tool calls ran, who approved them and what it cost, while seeing nothing you would not want a broad audience to read.

**Before you start.** Read Chapters 6 (hooks), 7 (credential IDs) and 24 (monitoring). Familiarity with distributed tracing (spans, trace IDs) helps; the essentials are explained. Everything runs offline; the lab tracer has no dependencies.

**What you will build.** A tracer that records an agent run as nested spans using OpenTelemetry generative-AI attribute names, redacts prompts and completions to a hash and a length by default, attaches hook decisions and credential IDs to tool-call spans, attributes cost per run, and flags runs whose token use spikes.

::: roadmap
**Level:** intermediate · **Time:** about 35 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 6, 7 and 24.

1. What observability must answer for AI systems
2. Spans and traces, and the OpenTelemetry GenAI conventions
3. What to record, and what never to record
4. Content is personal data: redaction by default
5. Cost attribution and token anomalies
6. From traces to monitors
7. Hands-on: a redacted trace, a cost, a spike
:::

::: keyterms
- **Trace**: the record of one end-to-end operation (an agent run), made of spans.
- **Span**: one timed step (a model call, a tool call, an approval), with attributes and a parent.
- **OpenTelemetry (OTel)**: the open standard for traces, metrics and logs.
- **GenAI semantic conventions**: OTel's standard attribute names for model calls (`gen_ai.*`).
- **Redaction**: recording a hash and length instead of content.
- **Cost attribution**: summing tokens and cost by run, agent, tenant and feature.
- **Token anomaly**: a run whose token use is far above normal.
- **Restricted store**: a separate, access-controlled, short-retention store for content, if needed at all.
:::

## Why this matters

When an agent does something surprising, three questions must be answerable within minutes:

1. **What did the model see?** Which model version, which context, which tool results.
2. **What ran?** Which tool calls, with which arguments, allowed or denied by which hook.
3. **Who approved it?** Which human, under which credential, at what time.

Monitoring (Chapter 24) also needs signals: rates, latencies, token use, denials by hook. Traces provide both. But AI traces are dangerous by default: prompts and completions contain whatever users and documents contained, so a naive tracing setup copies every sensitive input into a log platform with broad access and long retention. This chapter is about getting the first benefit without the second cost.

## Core concepts

### Spans and traces

A run is a **tree of spans**:

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[dk,text width=9.2cm,align=left] (run) at (4.6,1.8) {agent.run \hfill\tiny run\_id, agent\_id, user (subject hash)};
  \node[bx,text width=4.2cm,align=left] (m1) at (2.1,0.8) {gen\_ai.chat \hfill\tiny model, tokens, prompt hash};
  \node[ok,text width=4.6cm,align=left] (t1) at (7.1,0.8) {tool.call lookup\_cve \hfill\tiny H1 allow};
  \node[bx,text width=4.2cm,align=left] (m2) at (2.1,-0.2) {gen\_ai.chat \hfill\tiny model, tokens};
  \node[ok,text width=4.6cm,align=left] (t2) at (7.1,-0.2) {tool.call create\_ticket \hfill\tiny H5b, floor P1};
  \node[hl,text width=4.6cm,align=left] (ap) at (7.1,-1.2) {approval \hfill\tiny approver, credential id};
  \draw[navy!50] (0.0,1.5) |- (m1.west); \draw[navy!50] (0.0,1.5) |- (m2.west);
  \draw[navy!50] (4.85,1.5) |- (t1.west); \draw[navy!50] (4.85,1.5) |- (t2.west);
  \draw[navy!50] (5.0,-0.5) |- (ap.west);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: an agent run as a tree of spans. The root span, agent.run, carries the run ID, agent ID and a hash of the user subject. Under it are two model-call spans (gen\_ai.chat) carrying the model, token counts and a prompt hash, and two tool-call spans: lookup\_cve, allowed by hook H1, and create\_ticket, checked by hook H5b with a P1 floor. Under create\_ticket is an approval span carrying the approver and the credential ID.
:::

**OpenTelemetry** is the common standard, and its **generative-AI semantic conventions** define attribute names such as `gen_ai.request.model`, `gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens`. Using standard names means any OTel-compatible back end can chart cost and latency without custom parsing. The conventions are still evolving; check the current version before you build dashboards on them.

### What to record, and what never to record

| Span | Record | Never record |
|---|---|---|
| Run | run ID, agent ID, user subject (or its hash), tier, mode | User's name or email in clear |
| Model call | exact model ID, input/output tokens, latency, stop reason, prompt and completion **hash and length** | Full prompt or completion (by default) |
| Tool call | tool name, argument **hash**, hook decision, floor value, credential **ID**, latency, status | Credentials or tokens; raw arguments containing personal data |
| Approval | approver identity, decision, time, credential ID | Free-text comments that may contain personal data |
| Error | error class, hook, status code | Free-text error messages that echo inputs |

The rule of thumb: record **identifiers, decisions, counts and hashes**. The hash lets an investigator confirm "this is the prompt we think it was" when content is retrieved from the restricted store, without the trace platform holding the content.

### Content is personal data

Prompts and completions contain whatever users and documents contained: HR records, customer messages, source code, secrets pasted by mistake. If an investigation genuinely needs content:

- capture it into a **restricted store**, separate from general logs;
- with **short retention** (for example 30 days) and **access logging**;
- only for systems and periods where the need is documented;
- and register that store in the P4 inventory (Chapter 14), with erasure.

Exporting traces to a vendor's observability platform is a **data transfer** that needs the P2 screen and P4 review, like any other provider.

### Cost attribution and token anomalies

Sum tokens and cost by **run, agent, tenant and feature**. Two reasons:

- **Budget**: you need to know which feature costs what, and to set gateway caps (Chapter 23).
- **Security signal**: a sudden rise in tokens per run can mean an injection loop, exfiltration through long outputs, or an agent stuck retrying. It can also mean benign change: longer documents, a new prompt. Spikes are a reason to look, not a verdict.

### From traces to monitors

Traces become the banded metrics of Chapter 24:

- denial rates by hook (a rise in H1 denials suggests injection attempts);
- escalation rate and share of P1 decisions;
- tokens per run;
- approval latency and approval rate per reviewer.

The **denominators still come from the system of record**, not from traces: a trace pipeline that drops spans must not make missing work disappear.

::: tryit
Find one log line or trace from an AI feature you know. Does it contain the model version? The tokens? Any prompt text? Any personal data? Would you be comfortable if everyone with log access read it?
:::

## Practical demonstration

### Step 1: A redacted trace with decisions and cost

```python
from solutions import ch25
ch25.q1_trace()
# {'prompt': {'sha256': 'b118c5a7b9e0d711', 'chars': 32},
#  'spans': ['gen_ai.chat', 'tool.call', 'agent.run'],
#  'cost': 0.00375}
```

The model-call span records the prompt as a hash and a length. The tool-call span records the tool name, argument hash, hook decision, floor, credential ID and approver. The cost (at illustrative prices of 3 and 15 USD per million tokens) is 0.00375 USD for this run. With `capture=True`, the prompt text is recorded instead: an explicit, reviewable choice.

### Step 2: Flag a token spike

```python
ch25.q3_token_spike({"r1": 1200, "r2": 1100, "r3": 1300, "r4": 9000})
# ['r4']
```

### The tracer, annotated

From `code/aidlc/observability.py`.

```python
class Tracer:
    def __init__(self, capture_content: bool = False, clock=time.monotonic):
        self.spans, self.capture, self.clock, self._stack = [], capture_content, clock, []  # (1)

    @contextmanager
    def span(self, name: str, **attrs):
        sid = uuid.uuid4().hex[:16]
        parent = self._stack[-1] if self._stack else None                      # (2)
        rec = {"name": name, "span_id": sid, "parent": parent,
               "attrs": dict(attrs), "start": self.clock()}
        self._stack.append(sid)
        try:
            yield rec
            rec["status"] = "OK"
        except Exception as e:
            rec["status"] = f"ERROR {type(e).__name__}"                        # (3)
            raise
        finally:
            rec["end"] = self.clock(); self._stack.pop(); self.spans.append(rec)

    def content(self, text: str) -> dict:
        if self.capture:
            return {"text": text}
        return {"sha256": hashlib.sha256(text.encode()).hexdigest()[:16],
                "chars": len(text)}                                            # (4)

    def model_call(self, rec, model, prompt, completion, tokens_in, tokens_out):
        rec["attrs"].update({"gen_ai.request.model": model,
                             "gen_ai.usage.input_tokens": tokens_in,
                             "gen_ai.usage.output_tokens": tokens_out,         # (5)
                             "prompt": self.content(prompt),
                             "completion": self.content(completion)})
```

1. Content capture is **off by default**; turning it on is a constructor argument you can find in review.
2. Spans nest automatically, so a trace is a tree.
3. Errors record the exception **class**, not its message, which could echo inputs.
4. Redaction: a truncated SHA-256 and a length. Enough to match against a restricted store; not enough to read.
5. Standard GenAI attribute names, so any OTel back end can aggregate them.

::: troubleshoot
- **Span order looks reversed**: spans are appended when they *end*, so children appear before parents; sort by start time for display.
- **Costs are zero**: the model-call spans lack the `gen_ai.usage.*` attributes; check that every model call goes through `model_call`.
- **Content appears in traces unexpectedly**: search for `capture_content=True` and for attributes added by hand; content should arrive only through `content()`.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Logging full prompts and completions by default | Logs become the largest store of sensitive data | Hash and length by default; restricted store if needed |
| Logging credentials or bearer tokens | Anyone with log access can act as the agent | Log credential IDs only |
| Free-text error messages | Echo user input into logs | Error classes and codes |
| Exporting traces to a vendor without review | Unscreened data transfer | P2 and P4 review for the observability platform |
| Monitors computed only from traces | Dropped spans hide dropped work | Denominators from the system of record |
| Custom attribute names | Every dashboard is bespoke | OTel GenAI conventions |
| No cost attribution | Budgets fail; spikes go unnoticed | Tokens and cost per run, agent, tenant, feature |

## Security, privacy and governance

- **Never log credentials or tokens**; use IDs (Chapter 7).
- **Traces are evidence**: protect their integrity and retention like the audit log; an investigation depends on them.
- **Traces are a P4 store**: classification, retention, access, erasure (Chapter 14).
- **Data subject requests** reach traces too; a user subject hash lets you find a person's runs without storing their identity in clear.
- **Frameworks.** ISO/IEC 42001 Annex A event logging controls and NIST AI RMF MEASURE 3 (tracking risks over time).

**Running example.** SYS-06 traces each recommendation with alert ID, technique ID, the hooks that fired and the analyst's decision, with no alert text. When a burst of H1 denials appears one evening (an agent repeatedly asking for an `isolate_all_hosts` tool it is never offered), the trace shows which alerts preceded it, and the alert IDs lead investigators to the attacker-written process names in the EDR, without any alert text being copied into the trace platform.

::: foryou
**CISO or DPO:** ask what AI traces contain, where they are stored, for how long and who can read them; content capture should be the exception, documented. **Security architect:** standardise on OTel GenAI attributes and a redaction-by-default tracer library for every AI team. **Engineer:** put hook decisions, floors and credential IDs on tool spans; never log raw arguments or error messages. **Auditor:** pull one trace end to end and check you can see model version, tool calls, approver and cost, and no content or credentials.
:::

## Enterprise use case

**The one-trace review (20 minutes).** Ask for one trace of a real AI decision, end to end. Check that you can see:

- the exact model version and token counts;
- every tool call with its hook decision;
- the approver and the credential ID;
- the cost of the run;

and that you cannot see prompts, completions, credentials or personal data in clear. Most first reviews find either too little (no tool-call spans) or too much (full prompts in a shared log index).

## Key takeaways

- Trace every model call, tool call and approval; attribute every token.
- Record identifiers, decisions, counts and hashes; content by exception, in a restricted store.
- Never log credentials; log their IDs.
- Use the OTel GenAI conventions, checked against the current version.
- Traces feed monitors; the system of record still provides the denominators.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch25.py`; answers and hints are in Appendix D._

1. **[D, 10 min]** List the attributes you would put on a tool-call span for SYS-01A.
2. **[C, 10 min]** Where would full prompts be stored if an investigation needs them, and for how long?
3. **[E, 10 min]** Token use per run doubled overnight. Detect it with `q3_token_spike`, then give two security explanations and one benign one.
4. **[C, 5 min]** Which trace fields could become personal data?
5. **[E, 10 min]** Produce a trace with and without content capture. What changes, and who should approve turning capture on?
6. **[P, 20 min]** Run the one-trace review on an AI system in your organisation.

## Further reading

_All links checked on 20 December 2026._

- OpenTelemetry, *Semantic conventions for generative AI systems* (opentelemetry.io/docs/specs/semconv/gen-ai).
- OpenTelemetry, *Traces* concepts (opentelemetry.io/docs/concepts/signals/traces).
- OWASP, *Logging Cheat Sheet* (cheatsheetseries.owasp.org).
- ISO/IEC 42001:2023, Annex A event logging controls (iso.org).
