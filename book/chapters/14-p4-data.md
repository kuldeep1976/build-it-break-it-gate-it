# Phase 4: Data Inventory and Governance

**Learning objective.** Inventory every place data can be read from or copied to, not only the fields a prompt uses, and make every piece of protective metadata fail restrictive. By the end of the chapter you should be able to find the stores a team forgot (caches, logs, evaluation sets, vendor analytics), prove that erasure reaches all of them, and decide whether "synthetic" evaluation data really is.

**Before you start.** Read Chapters 9 (permission-aware RAG) and 12 (the P2 screen). Everything runs offline.

**What you will build.** Checks over a small document estate: a chunk that lost its label becomes HR-only; a backup restored after an erasure is blocked by the tombstone but reported by the residual check; a "synthetic" evaluation set is scanned for real identifiers; and a copy kept longer than its source is flagged.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 25 minutes hands-on · **Prerequisites:** Chapters 9 and 12.

1. Stores, not fields: why P4 exists
2. The store inventory and how it reconciles with P2
3. Protective metadata fails restrictive
4. Copies never outlive their source
5. Erasure: tombstones, purges and the residual check
6. "Synthetic" is a claim to be scanned
7. Routing flags for counsel: children, disability, special categories
8. Hands-on: a lost label, a restored backup, a scan, a retention check
:::

::: keyterms
- **Store**: any place data is held: corpus, system of record, index, cache, log, trace, evaluation set, vendor analytics.
- **Store inventory**: the P4 record listing every store with owner, classification, retention, access and erasure path.
- **Protective metadata**: a label that, if wrong or missing, would relax a protection (audience, classification, consent, guardian flag).
- **Fail restrictive**: missing or unrecognised protective metadata takes its most restrictive value.
- **Copy**: a store derived from another (chunks, embeddings, cached answers, logs of answers).
- **Tombstone**: a durable record that a subject is erased, checked by every store and every restore.
- **Residual check**: a query across all registered stores proving none still holds an erased subject.
- **Synthetic data**: data generated to resemble real data without describing real people; a claim until scanned.
:::

::: realworld
**A sharing link that opened 38 terabytes.** In September 2023, Wiz disclosed that Microsoft's AI research team had published a GitHub repository, `robust-models-transfer`, inviting readers to download open-source image-recognition models from an Azure storage URL. The URL contained a shared access signature (SAS) token, first committed in July 2020. The token was scoped to the **entire storage account**, not just the models; it granted **full control**, not read-only; and its expiry had been changed to October 2051. The account held 38 TB of additional private data, including backups of two employees' workstations with passwords to Microsoft services, secret keys and more than 30,000 internal Teams messages from 359 employees. Wiz reported it on 22 June 2023; Microsoft revoked the token two days later and said no customer data was exposed. Wiz also pointed out that full control meant an attacker could have overwritten the models themselves.

The data that leaked was not training data. It was the data *around* an AI project: backups, chat logs, credentials, sitting in the same store as a public artefact. P4 exists to find those stores before someone else does.

*Source: Wiz Research, "38TB of data accidentally exposed by Microsoft AI researchers", 18 September 2023 (wiz.io/blog). Checked 20 December 2026.*
:::

## Why this matters

P2 screens **fields**: what the model is sent. P4 inventories **stores**: everywhere data lives because the system exists. They are different questions, and AI systems create stores quickly:

- the vector index and its embeddings (copies of the corpus);
- caches of retrieved chunks and of answers;
- conversation logs, traces and feedback ratings;
- evaluation sets built from real questions;
- the provider's own logs and analytics;
- notebooks, exports and backups made during development.

In the synthetic HR-assistant case behind this chapter, a security fix made retrieval run on behalf of the user, which was correct, and added a seven-day answer cache to keep it fast. The cache was declared "non-personal", held personal data, and was never screened. **The fix created the next finding.** P4 would have caught it, because P4 asks "where are all the copies?" every time the design changes.

## Core concepts

### Stores, not fields

Every store is a data element with its own record:

| Field | Example (SYS-02 answer cache) |
|---|---|
| Name and owner | `answer-cache`, HR platform team |
| Source(s) | Vector index, HR system of record |
| Classification | Personal (HR records) |
| Retention | 7 days |
| Access | Service identity `hr-reader-01` only |
| Labels carried | Audience, subject |
| Erasure path | Purge by subject; tombstone check on read |
| Region | Same as source |

The P4 store list and the P2 element list must **match in both directions**. A store found at P4 that P2 never screened reopens P2; an element P2 approved that no store records is a gap in the inventory.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[ok] (sor) at (0,0) {HR system\\of record\\\tiny source};
  \node[ok] (pol) at (0,-1.5) {Policy corpus\\\tiny source};
  \node[bx] (idx) at (3.0,-0.75) {Vector index\\\tiny chunks + embeddings};
  \node[hl] (cache) at (6.0,0.6) {Answer cache\\\tiny 7 days};
  \node[hl] (logs) at (6.0,-0.75) {Conversation logs\\\tiny + traces};
  \node[hl] (rate) at (6.0,-2.1) {Feedback ratings};
  \node[hl] (eval) at (9.2,-0.75) {Evaluation set\\\tiny built from real questions};
  \node[hl] (vend) at (9.2,0.75) {Provider logs\\\tiny vendor region};
  \draw[ar] (sor) -- (idx); \draw[ar] (pol) -- (idx);
  \draw[ar] (idx) -- (cache); \draw[ar] (idx) -- (logs); \draw[ar] (logs) -- (rate);
  \draw[ar] (logs) -- (eval); \draw[ar] (logs.north east) -- (vend);
  \node[font=\sffamily\tiny,text=inksoft,text width=10cm,align=center] at (4.6,-3.0) {every arrow makes a copy: each copy carries its source's labels and subject, and is reached by erasure};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the stores of SYS-02 and how copies flow. Two sources, the HR system of record and the policy corpus, feed the vector index of chunks and embeddings. The index feeds an answer cache kept for seven days and the conversation logs and traces. The logs feed feedback ratings, an evaluation set built from real questions, and the provider's logs in the vendor's region. A note says every arrow makes a copy, and each copy must carry its source's labels and subject and be reached by erasure.
:::

### Protective metadata fails restrictive

Some labels relax a protection when they say the right thing: an audience label that says "all employees", a classification that says "public", a consent flag that says "yes", a guardian flag that says "adult". For every such label, four rules apply:

1. **Missing or unrecognised means most restrictive.** No audience label means HR-only; no consent flag means no consent; an unrecognised classification means the highest.
2. **Not writable by the wrong party.** The AI's own identity, the data subject, and wide groups (all employees) must not be able to write the label that protects them. Otherwise an injected agent, or a curious user, can relax its own restrictions.
3. **Integrity-protected at T2 and above.** Changes are logged, reviewed, and blocked when they widen visibility without approval (the label-widening trigger from Chapter 9).
4. **Carried by every copy.** Chunks, embeddings, cache entries and log records keep the source's labels and subject.

**Find the unsafe direction for each decision.** For triage, the unsafe direction is "do less", so missing facts push priority up (Chapter 5). For HR disclosure, the unsafe direction is "disclose more", so missing labels push visibility down. Every input that could push a decision the unsafe way must fail to its safe value.

### Copies never outlive their source

A copy of personal data is personal data. So:

- its **retention** may not exceed its source's (a 10-year cache of a 7-year record is a violation in waiting);
- its **erasure SLA** may not be slower than its source's;
- its **region** must be permitted for the source's data.

### Erasure: tombstones, purges and the residual check

Chapter 9 introduced erasure for the index. P4 makes it estate-wide:

1. **Tombstone**: record that the subject is erased. Every store, and every **restore** from backup, checks tombstones before serving data.
2. **Purge**: delete the subject's records from every registered store.
3. **Residual check**: query every registered store for the subject. Operations runs it after every erasure request, and an empty result is the evidence that erasure is complete.

Backups need special care: you usually cannot edit them, so the tombstone is what prevents restored data from coming back to life. The residual check then reports the restored store, so it can be purged again.

### "Synthetic" is a claim to be scanned

Evaluation sets are often built quickly from real questions and real records, then labelled "synthetic". Before accepting the label:

- **scan** for real identifier shapes (corporate email domains, employee-ID formats, phone numbers, national IDs);
- **ask who produced it** and how (generated, anonymised, or copied);
- **require an independent approval with a purpose** for any real data in an evaluation set, plus its retention and erasure path.

### Routing flags for counsel

Some data raises legal questions that the AI team should not answer alone. P4 records **routing flags** that send the question to counsel:

- data that may cover **children** or **persons with disability**: under India's DPDP Act section 9(1), verifiable consent of a parent or lawful guardian applies. The DPDP (Removal of Difficulties) Order 2026 amended its coverage; check the current primary text;
- **special-category data** under GDPR (health, religion, trade-union membership and others);
- **employment data** in jurisdictions with works-council or employee-consultation rules.

::: tryit
Pick one AI system you know. Without looking at any documentation, list every store you think holds data because of it. Then ask its team for their list. The difference between the two lists is usually where the next incident is.
:::

## Practical demonstration

### Step 1: A chunk that lost its label

```python
from solutions import ch14
ch14.q2_missing_label()
# {'employee': [], 'manager': [], 'hr': ['c1']}
```

The chunk about a redundancy plan arrived with no audience label. Only HR can retrieve it. An ingestion bug produced a "can't find it" complaint, not a leak.

### Step 2: A restored backup after erasure

```python
ch14.q3_late_store()
# {'retrievable_by_emp7': [], 'residual': ['restored_backup']}
```

emp-7 was erased; later, a backup containing emp-7's record was restored as a new store. The tombstone stops it being served, and the residual check reports `restored_backup` so operations can purge it.

### Step 3: Scan "synthetic" data

```python
ch14.q4_scan_synthetic(["Asha E123456 asha@corp.example", "Test User 0000", "call 9876543210"])
# {'corporate_email': 1, 'employee_id': 1, 'indian_mobile': 1}
```

### Step 4: Copies that outlive their source

```python
ch14.q5_copy_retention({"hr_system": {"source": None, "retention_days": 2555},
                        "index": {"source": "hr_system", "retention_days": 2555},
                        "cache": {"source": "index", "retention_days": 3650},
                        "logs": {"source": "index", "retention_days": 30}})
# ['cache']
```

### Erasure and residual, annotated

From `code/aidlc/retrieval.py` (the `Estate` class).

```python
def register(self, name: str, chunks: list[Chunk]) -> None:
    self.stores[name] = list(chunks)                                           # (1)

def erase(self, subject: str) -> None:
    self.tombstones.add(subject)                                               # (2)
    for name in self.stores:
        self.stores[name] = [c for c in self.stores[name] if c.subject != subject]  # (3)

def residual(self, subject: str) -> list[str]:
    return sorted(n for n, cs in self.stores.items()
                  if any(c.subject == subject for c in cs))                    # (4)

# in retrieve():
if c.subject is not None and (c.subject in self.tombstones or c.subject != user):
    continue                                                                   # (5)
```

1. Every store must be registered. A store that is not registered is invisible to erasure and the residual check; the inventory is the control.
2. The tombstone is written first and kept permanently, so later restores and new stores honour it.
3. Purge removes the subject's records from every registered store *at the time of erasure*.
4. The residual check finds any registered store still holding the subject, including ones registered after the erasure. Operations runs it after every request and treats a non-empty result as an incident.
5. On read, tombstoned subjects are never served, even from a store that has not been purged yet.

::: troubleshoot
- **The residual check is empty but you know a copy exists**: the store is not registered, or its records lack the `subject` field. Fix the inventory and the copy's schema, not the query.
- **Everything is HR-only after an import**: the import dropped labels; fail-restrictive behaviour is working. Fix the import mapping.
- **The synthetic scan flags obviously fake data**: tune patterns to your real identifier formats, and record accepted false positives.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Inventorying the corpus but not the copies | Caches, logs and evaluation sets hold personal data | Every store is a data element |
| Declaring a cache "non-personal" | It holds answers about people | Classify by content, not by purpose |
| Missing labels default to visible | Ingestion errors become disclosures | Missing protective metadata is most restrictive |
| Letting the AI identity write labels | An injected agent relaxes its own limits | Labels written only by authorised humans or systems |
| Erasing the source only | Copies survive; restores resurrect data | Tombstone, purge every store, residual check |
| Trusting the word "synthetic" | Real data hides in evaluation sets | Scan, ask provenance, approve real data explicitly |
| Copies kept longer than sources | Retention violations accumulate | Copy retention ≤ source retention |

## Security, privacy and governance

- **Vendor analytics in another region is a data transfer.** Check it against the residency ADR (Chapter 13) and the provider terms (Chapter 12).
- **Storage credentials are data access.** A storage URL with a broad, long-lived token (as in the Microsoft case) is an access path to every store it covers; inventory and scope them.
- **Records of processing.** The store inventory doubles as evidence for GDPR Article 30 records and DPDP safeguards (Chapter 28).
- **Frameworks.** ISO/IEC 42001 Annex A data controls (data for AI systems: acquisition, quality, provenance and preparation) and NIST AI RMF MAP and MEASURE data subcategories map directly to the inventory; cite with versions (Chapter 29).

**Running example.** SYS-02's store list grew from three to seven during P4: policy corpus, HR system of record, vector index, answer cache, conversation logs, feedback ratings and the evaluation set. Two of them (the cache and the ratings) were not in the P2 screen, so P2 reopened. The evaluation set was labelled synthetic; the scan found eleven real employee IDs, which were replaced and the change recorded.

::: foryou
**CISO or DPO:** make "where are all the copies?" a standing P4 question, and ask for the residual check output for a recent erasure request. **Security architect:** design every copy to carry labels and subject from the start; retrofitting them is expensive. **Engineer:** register every store you create, including caches and evaluation sets, and write a test that erases a subject and asserts an empty residual. **Auditor:** reconcile the P4 store list with the P2 screen and the DPIA; differences in either direction are findings.
:::

## Enterprise use case

**"Where are all the copies?" (45 minutes).** With the system owner and an engineer:

1. List every store; compare with the P2 screen and the DPIA.
2. For each personal store, check retention and the erasure path.
3. Ask what happens when a protective label is missing, and who can change it.
4. Erase a test subject live and run the residual check.
5. Scan the evaluation set for real identifiers.

Step 4 is the one teams remember: watching a residual check find a forgotten copy turns data governance from a document into a demonstration.

## Key takeaways

- P2 screens fields; P4 inventories stores, and the two lists reconcile both ways.
- Every store is a data element; every copy carries its source's labels and subject.
- Missing protective metadata means most restrictive, and the AI's identity cannot write it.
- Copies never outlive their source: retention, erasure SLA and region.
- Erasure is complete only when the residual check returns empty, including after restores.
- "Synthetic" is a claim to be scanned.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch14.py`; answers and hints are in Appendix D._

1. **[P, 20 min]** List every store a RAG assistant you know reads from or writes to. How many are in its DPIA?
2. **[E, 10 min]** Register a chunk with no audience label and retrieve it as each role. What does your own vector database do with a missing label today?
3. **[E, 15 min]** Erase a subject, then register a restored backup that contains them. What do retrieval and the residual check show? Then design the residual check for a semantic cache: what makes it harder than for a table?
4. **[E, 10 min]** Your team calls its evaluation set "synthetic". Scan a sample, and name the three checks you would run before accepting the label.
5. **[E, 10 min]** Check a store list for copies kept longer than their source. What should happen to the offending copy?
6. **[D, 15 min]** For SYS-01A, the triage agent, identify the unsafe direction of its decision and list every input that must fail to its safe value.

## Further reading

_All links checked on 20 December 2026._

- Wiz Research, "38TB of data accidentally exposed by Microsoft AI researchers", 18 September 2023 (wiz.io/blog).
- European Data Protection Board, *Guidelines 01/2025 on Pseudonymisation* and earlier guidance on anonymisation (edpb.europa.eu).
- UK Information Commissioner's Office, *Right to erasure* guidance (ico.org.uk).
- ISO/IEC 42001:2023, Annex A controls on data for AI systems (iso.org).
- Ministry of Electronics and IT, India, *Digital Personal Data Protection Act, 2023*, section 9, and current amendments (meity.gov.in).
