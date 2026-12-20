# Phase 4: Data Inventory and Governance

**Learning objective.** Inventory every place data can be read from, not only the fields a prompt uses, and make protective metadata fail restrictive.

## Why this matters

P2 screens fields; P4 inventories stores. In the synthetic HR-assistant case, a security fix that made retrieval run on behalf of the user created a seven-day answer cache. The cache was declared non-personal, held personal data, and was never screened. The fix created the next finding.

## Core concepts

**Stores, not fields.** Corpora, systems of record, user input, logs, caches, vector indexes, evaluation sets, vendor analytics. Each one is an element with retention, access and an erasure path. P4 and P2 element lists must match in both directions, and a store found at P4 reopens P2.

**Protective metadata fails restrictive.** Any label that can relax a protection (audience or ACL, classification, consent status, a guardian flag):

- takes its most restrictive value when missing or unrecognised;
- may not be writable by the AI's identity, the data subject or a wide group;
- needs integrity protection at T2 and above;
- must be carried by every copy (chunks, caches, indexes).

**Copies never outlive their source.** A copy of personal data is personal. Its retention and erasure SLA may not exceed its source's.

**Erasure is a tombstone plus a purge of every registered store,** and a `residual()` check that operations runs after every erasure request.

**"Synthetic" is a claim to be scanned.** Evaluation data labelled synthetic is scanned for real identifiers. Real data in an evaluation set needs an independent approval with a purpose.

**Routing flags.** Where personal data may cover children or persons with disability, India's DPDP Act s.9(1) raises a verifiable-consent question for counsel. As amended by the DPDP (Removal of Difficulties) Order 2026, it covers both groups; check the primary text.

## Practical demonstration

```python
# chunk lost its label -> treated as hr_only -> hidden
e.retrieve("redundancy", "emp-7", "manager")
# [] ; a store registered later is still blocked by the tombstone
e.erase("emp-7"); e.residual("emp-7")
```

## Security, privacy and governance

- Find the unsafe direction for each decision, then make every input that pushes that way fail to its safe value. For triage the safe direction is "do more"; for HR disclosure it is "disclose less".
- Vendor analytics in another region is a data transfer. Check it against the residency ADR (Chapter 13).

**Running example.** SYS-02's store list grew from three to seven during P4: policy corpus, HR system of record, vector index, answer cache, conversation logs, feedback ratings and the evaluation set. Two of them (the cache and the ratings) were not in the P2 screen, so P2 reopened.

## Enterprise use case

**"Where are all the copies?" (45 minutes).** List the stores, compare them with the P2/DPIA list, check retention and erasure per personal store, ask what happens when a label is missing and who can change it, then erase a test subject live and run the residual check.

## Key takeaways

- Every store is a data element; every copy carries its source's labels.
- Missing protective metadata means most restrictive.
- Erasure is only complete when the residual check returns empty.

## Practical questions

1. List every store a RAG assistant you know reads from or writes to. How many are in its DPIA?
2. A chunk's audience label is missing. What does your vector database do today?
3. Design the residual check for a semantic cache. What makes it harder than for a database table?
4. Your team calls its evaluation set "synthetic". What three checks would you run before accepting that?
