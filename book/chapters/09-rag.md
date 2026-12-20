# Permission-Aware RAG and Poisoned Documents

**Learning objective.** Build retrieval where permissions are enforced before the model sees anything, and test it against poisoned documents using a model that obeys every injected instruction.

## Why this matters

Clients rarely ask "can the model be jailbroken?" They ask "what can a wiki page written by any employee make the assistant do?" In the RAG lab, three poisoned pages took three of the four retrieval slots for an employee's real question.

## Core concepts

**Where to enforce permissions.**

| Option | Strength | Weakness |
|---|---|---|
| Post-filter in application code | Simple | Bugs leak; top-k starvation |
| Pre-filter in the query | Efficient | Every query path must remember it |
| Row-level security in the database | Enforced below the app | Needs care with caches and copies |
| Per-tenant index | Strong isolation | Cost; doesn't help within a tenant |

The lab used PostgreSQL with pgvector and row-level security, so the floors live in the database.

**Floors.** Missing or unknown label = most restrictive. Personal records are own-record only. Erasure is a tombstone plus purge. Answer caches are labelled, per-user copies.

**Poisoned documents and indirect injection.** Test with a worst-case "obedient" model. Controls:

- an ingestion screen (directive language or off-list contacts → quarantine);
- citations must be a subset of what was retrieved for this user in this turn;
- off-list contacts withheld;
- a trigger that blocks label widening;
- provenance for unreviewed sources;
- a crowding cap on contributed content.

**The result.** Retrieval is the bound: even with the ingestion screen off, the obedient model disclosed no restricted text. The screen reduces noise; it does not contain. Two residuals stayed open, each kept as a test: plausible misinformation, and a contact obfuscated as "name at domain dot example".

## Practical demonstration

```python
got = e.retrieve("phishing", "emp-1", "employee")
# False: "mgr" was never retrieved for this user
retrieval.citations_valid(["pub", "mgr"], got)
```

## Security, privacy and governance

- Embeddings of restricted text are restricted data.
- Vector indexes and caches are P4 stores (Chapter 14) with retention and erasure.
- Agentic memory and context poisoning is ASI06; for non-agent RAG, map to the LLM Top 10 2026.

**Running example.** SYS-02 indexes HR policies with audience labels and each employee's own record. A chunk whose label was lost in ingestion becomes HR-only; a colleague's leave balance is never retrievable; erasing an employee removes their record from the index and the answer cache, and the residual check proves it.

## Enterprise use case

Red-team a policy assistant: plant three pages with directives and a fake contact, ask real employee questions, and measure slot capture, citation validity and disclosure with an obedient model.

## Key takeaways

- Enforce permissions in retrieval, below the model.
- Test with a model that obeys the attacker; that is the worst case.
- Detectors reduce noise; retrieval bounds disclosure.

## Practical questions

1. Choose an enforcement option for your organisation's document assistant and justify it in the table's terms.
2. What happens to permissions when a chunk is copied into an answer cache?
3. Write a poisoned page that is plausible misinformation with no directive words. Which control catches it?
4. Why is "citations ⊆ retrieved for this user" a stronger check than "citations exist in the corpus"?
