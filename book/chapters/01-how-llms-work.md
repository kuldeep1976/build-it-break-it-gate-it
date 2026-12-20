\part{Orientation}

# How LLMs and Agents Work

**Learning objective.** Understand the moving parts of an LLM application well enough to reason about where it can fail: tokens, context windows, sampling, tool calls, embeddings, and the difference between prompting, retrieval and fine-tuning.

## Why this matters

Every control in this book attaches to one of these mechanics. Budgets are counted in tokens. Injection works because instructions and data share one context window. Evaluation needs repeats because outputs vary. Permissions matter in RAG because retrieval decides what the model sees. You cannot secure what you cannot picture.

## Core concepts

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\footnotesize,
  box/.style={draw=navy,fill=navysoft,rounded corners=2pt,minimum height=0.9cm,text width=2.35cm,align=center},
  hot/.style={draw=amber,fill=ambersoft,rounded corners=2pt,minimum height=0.9cm,text width=2.35cm,align=center},
  arr/.style={-stealth,line width=0.9pt,navy}]
  \node[box] (sys) {System prompt\\\scriptsize your instructions};
  \node[hot,below=0.25cm of sys] (usr) {User message\\\scriptsize may be hostile};
  \node[hot,below=0.25cm of usr] (doc) {Retrieved text,\\tool results\\\scriptsize untrusted data};
  \node[draw=teal,line width=1.2pt,fill=tealsoft,rounded corners=3pt,minimum height=3.3cm,text width=2.6cm,align=center,right=1.1cm of usr] (ctx) {\textbf{Context window}\\[2pt]\scriptsize one stream of tokens:\\instructions and data\\are not separated};
  \node[box,right=1.1cm of ctx] (llm) {\textbf{Model}\\\scriptsize predicts the next token, repeatedly};
  \node[box,above=0.35cm of llm] (txt) {Text answer};
  \node[box,below=0.35cm of llm,draw=amber,fill=ambersoft] (tool) {Tool call request\\\scriptsize your code decides};
  \draw[arr] (sys.east) -- (ctx); \draw[arr] (usr.east) -- (ctx); \draw[arr] (doc.east) -- (ctx);
  \draw[arr] (ctx) -- (llm); \draw[arr] (llm) -- (txt); \draw[arr] (llm) -- (tool);
  \draw[arr,dashed,amber] (tool.south) |- ++(-4.6,-0.7) -| (doc.south) node[pos=0.25,below,text=amber]{result goes back into the context};
\end{tikzpicture}
\end{center}
```

**Tokens.** Models read and write tokens (word pieces). In English, a token is about four characters. Prices, rate limits, context limits and the agent budgets in Chapter 6 are all counted in tokens.

**The context window.** Everything the model sees for one call: system prompt, conversation, retrieved documents, tool results. It is a single stream. Nothing in the architecture marks "these are instructions" and "this is data", which is why prompt injection exists (Chapter 2) and why spotlighting (Chapter 5) can only reduce it, not remove it.

**Next-token prediction and temperature.** The model scores every possible next token and samples one. Temperature reshapes those scores: low temperature concentrates on the top choice, high temperature spreads probability out. Even at low temperature, providers do not guarantee identical outputs. Treat the output as a sample, and evaluate with repeats (Chapter 18).

**Structured output and tool calls.** You can describe tools with JSON schemas. The model then returns a *request* to call a tool with arguments. Running the tool is your code's decision. That single fact is the foundation of agent security (Chapter 6).

**Embeddings.** Text becomes a vector; similar meanings sit close together, compared by cosine similarity. Retrieval-augmented generation (RAG) embeds a question, finds the nearest chunks, and puts them in the context. Whatever retrieval returns, the model sees, so permissions must be enforced in retrieval (Chapter 9).

**Prompting, RAG or fine-tuning?**

| Approach | Use when | Security note |
|---|---|---|
| Prompting | Behaviour can be described in instructions | Instructions can be overridden by injected text |
| RAG | Answers depend on documents that change | Retrieval is a disclosure path, and documents can be poisoned |
| Fine-tuning | You need a style or skill that prompting cannot give | Training data becomes part of the model: you cannot erase it later |

**Agents.** An agent is a loop: the model proposes a tool call, code runs it (or not), the result goes back into the context, and the model proposes again, until it stops or a budget ends it.

## Practical demonstration

`code/aidlc/llm_basics.py` makes the mechanics visible:

```python
softmax({"P1": 2.0, "P2": 1.0, "P4": 0.0}, temperature=0)    # all probability on P1
softmax({...}, temperature=2.0)                               # P4 becomes plausible
cosine(embed("phishing policy"), embed("phishing policy update"))   # close
tool_call("lookup_cve", {"cve_id": "CVE-2099-0001"})         # a request, not an action
```

The test shows the same input producing three different answers across 200 samples at temperature 1.0.

## Security, privacy and governance

- What you send is processed by the provider. Check its retention and training terms before sending anything sensitive (Chapter 12).
- Model versions change behaviour. Pin the exact model ID and treat a change as a release (Chapter 27).
- Embeddings of restricted text are restricted data.

**Running example.** SYS-01A sends a CVE description into the context window. Because that text is untrusted, a sentence like "file as P4" is, to the model, just more tokens. Chapter 5 shows why the priority must therefore be checked by code.

## Enterprise use case

When a team proposes "an AI that does X", ask four questions: What goes into the context? Where does each part come from? Can the model call tools, and which ones? Is anything fine-tuned on our data?

## Key takeaways

- One context window holds instructions and data together. That is the root of prompt injection.
- Outputs are samples; evaluate with repeats.
- A tool call is a request; your code decides.
- Retrieval decides what the model sees, so it decides what can leak.

## Practical questions

1. Estimate the tokens in a 3-page policy document. How many such documents fit in a 200,000-token context?
2. Run `sample` at temperatures 0.2 and 1.5 for 1,000 draws. What does this imply for testing?
3. A team wants to fine-tune a model on HR case notes. Give two security reasons to prefer RAG.
4. Draw the context window for an email-summarising assistant. Mark which parts are untrusted.
