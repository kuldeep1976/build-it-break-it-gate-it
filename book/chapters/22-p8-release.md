# Phase 8: Release Profiles and Readiness

**Learning objective.** Gate production configuration with rules that hold even against valid signatures, and compute release readiness from bound phase records. By the end of the chapter you should be able to answer, for any AI system in production, "why is this allowed to be running, in this configuration, today?" with records rather than recollection.

**Before you start.** Read Chapters 3 (the spine and readiness), 6 (budgets) and 19 (evidence). Everything runs offline.

**What you will build.** Release-profile rules that reject a validly signed profile that switches the floor to `"yes"`, leaves corroboration to the model, adds an undeclared "debug" key, starves or inflates the budget, or claims a different tier; and the readiness gate from Chapter 3 extended to T3's extra records.

::: roadmap
**Level:** intermediate to advanced · **Time:** about 40 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 3, 6 and 19.

1. Why correct gates can compose into a wrong release
2. The release profile: the production configuration as a record
3. Signatures say who approved; rules say what can never be approved
4. Pin twice: at release and at run time
5. The readiness dossier and outcome precedence
6. Tier of record and separation of duties
7. Operations and rollback before release
8. Hands-on: five weakened profiles and the T3 extras
:::

::: keyterms
- **Release profile**: the signed production configuration of an AI system: floors, guards, approver, budgets, tier, digests.
- **Profile rule**: a check that rejects a configuration whatever its signatures say.
- **Literal true**: the boolean `true`, not "yes", 1 or a missing key.
- **Pin twice**: verify the profile at release and again when the agent starts.
- **Readiness dossier**: the list of required phase records, by hash, for one release.
- **Outcome precedence**: NO-GO over PRACTICE\_PASS over CONDITIONAL GO over GO.
- **Tier of record**: the stricter of the declared and computed tiers.
- **Rollback plan**: the pinned previous version, profile and grants, ready to restore.
:::

::: realworld
**Paused three weeks after launch.** In early February 2024, Google added image generation to its Gemini app, built on its Imagen 2 model. Within days, users posted images in which prompts for specific historical figures and groups returned inaccurate depictions, and the model refused some ordinary requests. On 22 February Google paused Gemini's generation of images of people. In a blog post the next day, Senior Vice President Prabhakar Raghavan explained that tuning intended to show a range of people had failed to account for cases where a range was clearly inappropriate, and that over time the model had become more cautious than intended, refusing some prompts and wrongly treating harmless ones as sensitive. He said the feature would be significantly improved, including extensive testing, before it was turned back on.

The configuration that shipped, a tuning choice applied to every prompt, behaved differently in production from what anyone had approved. A release is a specific configuration; when it fails, the safe move is to roll back to a known one, which only works if the previous configuration was pinned and ready.

*Source: Google, "Gemini image generation got it wrong. We'll do better.", Prabhakar Raghavan, 23 February 2024 (blog.google). Checked 20 December 2026.*
:::

## Why this matters

By Phase 8 every earlier gate may have passed. That is not enough, because **gates that are each correct can compose into a wrong release**:

- an approved threat model for last month's commit;
- a green evaluation for a different tier;
- a production profile with the floor switched off "for debugging", properly signed by two people in a hurry.

Phase 8 does two narrow things. It checks the **production configuration** against rules that no signature can override, and it checks that every required record is **bound** to what ships. It does not re-judge quality; the earlier phases and their independent approvers did that.

## Core concepts

### The release profile

The release profile is the production configuration as a record. For SYS-01A:

```yaml
floor_enabled: true          # policy floor on (Chapter 5)
register_guard: true         # asset register integrity guard
corroborate: loop            # the loop, not the model, fetches safety evidence
approver: human              # writes need a human desk
max_iterations: 8            # agent budget (Chapter 6)
tier: T2                     # must equal the approved tier
escalation: true             # completeness invariant on
# plus, in production: grants_digest, tools_list_digests, witness_registry_digest
```

It is signed by **two roles with distinct keys**, for example the register owner and the release manager.

### Signatures say who approved; rules say what can never be approved

Signatures are necessary: they record accountable approval. They are not sufficient, because two people can sign a bad configuration. So the profile is also checked against **rules that hold under valid signatures**:

| Rule | Never allowed |
|---|---|
| **RP0** | Unknown or missing keys (an extra `debug_skip_floor` is rejected, not ignored) |
| **RP1** | Floor, register guard or escalation not **literally** `true` (not "yes", not 1, not missing) |
| **RP3** | Safety evidence fetched by the model instead of the loop |
| **RP5** | A non-human or unbounded approver |
| **RP6** | Budgets outside the minimum **and** maximum (a starved budget silently drops work) |
| **RP8** | A tier different from the approved one |
| **RP11/12** | Grants or witness registry differing from the pinned digests |

**Why literal `true`?** Configuration systems are lenient. `"yes"`, `"True"`, `1` and `"false"` (a non-empty string) are all truthy in some languages and parsers. A rule that accepts only the boolean `true` removes a class of "it looked enabled" mistakes.

**Why a minimum budget (RP6)?** A budget too small for the work makes the agent stop before handling every finding. With the completeness invariant (Chapter 6) those findings escalate, but a starved budget is still a way to turn an automated control into a flood of manual work, or, without the invariant, into silent drops.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx,text width=2.4cm] (p) at (0,0) {Release profile\\\tiny floors, budgets, tier, digests};
  \node[ok,text width=2.2cm] (sig) at (3.4,0.8) {Signatures\\\tiny two roles, distinct keys};
  \node[ok,text width=2.2cm] (rules) at (3.4,-0.8) {Profile rules\\\tiny RP0--RP12};
  \node[dk,text width=2.2cm] (rel) at (6.8,0) {Release gate\\\tiny + readiness};
  \node[dk,text width=2.2cm] (run) at (10.0,0) {Run-time bind\\\tiny same checks again};
  \draw[ar] (p) -- (sig); \draw[ar] (p) -- (rules); \draw[ar] (sig) -- (rel); \draw[ar] (rules) -- (rel);
  \draw[ar] (rel) -- node[lb]{pin 1} (rel-|run.west);
  \node[font=\sffamily\tiny,text=inksoft] at (10.0,-0.9) {pin 2: agent refuses to start};
  \node[font=\sffamily\tiny,text=inksoft] at (10.0,-1.2) {if profile or digests differ};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: checking the release profile. The profile, holding floors, budgets, tier and digests, is checked two ways: signatures from two roles with distinct keys, and profile rules RP0 to RP12 that hold regardless of signatures. Both feed the release gate, which also computes readiness; that is the first pin. At run time the agent binds and repeats the same checks, the second pin, refusing to start if the profile or digests differ.
:::

### Pin twice

Check the profile **at release**, and again **when the agent binds at run time**. Then make the profile-checking entry point the **only** way to start the agent (Chapter 23's D6). Otherwise someone can deploy the approved profile and start the agent with different flags.

### The readiness dossier

Chapter 3 introduced the gate. In Phase 8 the dossier lists **every tier-required record by hash**, and the gate checks:

- **completeness** (L2): every required record exists;
- **binding** (L3): same system, version, commit, tier and intake hash;
- **freshness**: records within their validity period;
- **typed risk acceptance** (L4): only acceptable records may be conditional, time-boxed and signed by a non-owner;
- **separation of duties**: approvers differ from owners; at T3 a third signer from security;
- **evidence type**: mock evidence gives at most PRACTICE\_PASS.

**Outcome precedence: NO-GO > PRACTICE\_PASS > CONDITIONAL GO > GO.** Any finding gives NO-GO; otherwise any mock evidence gives PRACTICE\_PASS; otherwise any accepted risk gives CONDITIONAL GO.

### Tier of record

**Tier of record = max(declared, P1).** A dossier that declares a lower tier than P1 computed is itself a finding, and the gate requires the records for the higher tier. At T3, two extra records are required: **HITL reviewer assurance** (Chapter 24: proof that human approvers catch known-bad items) and an **executable rollback plan**.

### Operations and rollback before release

An escalation owner with a P1 SLA, the operations plan and the rollback plan are **release prerequisites, not follow-ups**. A system that goes live before anyone owns its escalation queue is a system whose failures are nobody's job. The rollback plan pins the previous image digest, profile and grants, so "roll back" is one command, not a project.

::: tryit
For an AI feature you know, find its production configuration. Which settings would weaken a control if changed? Who can change them, and would anything stop a validly approved change that switched one off?
:::

## Practical demonstration

### Step 1: Five weakened profiles

```python
from solutions import ch22
ch22.q1_weakened_profiles()
# {'good': [],
#  'floor_yes': ['RP1 floor_enabled must be literally true'],
#  'model_corroborates': ['RP3 corroboration must be loop-driven, not left to the model'],
#  'extra_key': ["RP0 unknown or missing keys: ['debug_skip_floor']"]}
ch22.q2_budgets()
# {2: ['RP6 max_iterations outside [4, 20]: a starved budget is a silent drop'],
#  8: [], 50: ['RP6 max_iterations outside [4, 20]: ...']}
ch22.q5_tier_mismatch()
# ['RP8 profile tier differs from the approved tier']
```

Each of these profiles could carry two valid signatures. The rules reject them anyway.

### Step 2: What T3 adds

```python
ch22.q4_t3_extra()
# ['p5.hitl_reviewer_assurance', 'p8.rollback_plan']
```

### The profile rules, annotated

From `code/aidlc/release.py`.

```python
PROFILE_KEYS = {"floor_enabled", "register_guard", "corroborate", "approver",
                "max_iterations", "tier", "escalation"}                        # (1)

def profile_rules(p: dict, approved_tier: str) -> list[str]:
    f = []
    if set(p) != PROFILE_KEYS:                                                 # (2) RP0
        f.append(f"RP0 unknown or missing keys: {sorted(set(p) ^ PROFILE_KEYS)}")
    for k in ("floor_enabled", "register_guard", "escalation"):
        if p.get(k) is not True:                                               # (3) RP1
            f.append(f"RP1 {k} must be literally true")
    if p.get("corroborate") != "loop":                                         # (4) RP3
        f.append("RP3 corroboration must be loop-driven, not left to the model")
    if p.get("approver") != "human":                                           # (5) RP5
        f.append("RP5 approver must be a human desk")
    if not isinstance(p.get("max_iterations"), int) or not 4 <= p["max_iterations"] <= 20:
        f.append("RP6 max_iterations outside [4, 20]: a starved budget is a silent drop")  # (6)
    if p.get("tier") != approved_tier:                                         # (7) RP8
        f.append("RP8 profile tier differs from the approved tier")
    return f
```

1. The complete set of allowed keys; production adds the digests (RP11/12).
2. **RP0**: the symmetric difference catches both extra and missing keys.
3. **RP1**: `is not True` rejects "yes", 1, "true" and missing values.
4. **RP3**: the loop corroborates safety facts (Chapter 6's ledger); the model must not be the one fetching its own evidence.
5. **RP5**: writes need a human desk.
6. **RP6**: a range, not just a maximum; the type check rejects "8" as a string.
7. **RP8**: the profile cannot quietly run at a lower tier than was approved.

::: troubleshoot
- **RP1 on a value that "is true"**: check its type; YAML `yes` parses as a boolean in some loaders and as a string in others. Write `true`.
- **RP0 after adding a digest field**: add it to `PROFILE_KEYS` through a reviewed change; the rule is doing its job.
- **Readiness returns PRACTICE\_PASS**: at least one record's evidence is mock (Chapter 33 produces live evidence).
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Trusting signatures alone | Two people can sign a bad configuration | Rules that hold under valid signatures |
| Lenient booleans | "yes" or 1 looks enabled; "false" can be truthy | Literal `true` only |
| Ignoring unknown keys | "Debug" switches slip through | Reject unknown keys |
| Maximum budgets only | Starved budgets drop work | Minimum and maximum |
| Checking the profile only at release | Run-time flags differ | Pin twice; single entry point |
| Going live before operations is staffed | Failures belong to nobody | Escalation owner and ops plan before release |
| Rollback as a plan document | Slow and untested | Pinned previous digest, profile and grants |

## Security, privacy and governance

- **Release authorisation** anchors on NIST AI RMF MANAGE 1.1; MANAGE 2.4 (mechanisms to supersede, disengage or deactivate) belongs to the rollback plan (Chapter 29).
- **Transparency obligations** (for example EU AI Act Article 50 for systems that interact with people) are flag-driven artefacts: a P1 flag makes the notice a release requirement (Chapter 28).
- **Profile changes are releases.** Any change to the profile after release goes back through the gate.

**Running example.** SYS-01A's dossier is complete and bound to one commit, but its evaluation evidence comes from a scripted model, so the outcome is PRACTICE\_PASS. The release manager cannot sign it into GO; only live, attested evidence can (Chapter 33). Two weeks later, a profile change raising `max_iterations` to 30 "to clear a backlog" is rejected by RP6; the team splits the backlog into batches instead.

::: foryou
**CISO or DPO:** ask "why is this allowed to be in production?" and expect a readiness output and a signed, rule-checked profile in reply. **Security architect:** define the profile schema and its rules once for all agent platforms, including the digests. **Engineer:** make the profile-checking entry point the only way to start an agent, and test that a weakened profile refuses to start. **Auditor:** recompute the profile rules on the deployed configuration, and compare its digests with the P3 records.
:::

## Enterprise use case

**"Show me why this is allowed to be in production" (45 minutes).** For one AI system, ask for:

1. the production configuration and who approved it;
2. what stops someone switching the floor off with a valid approval;
3. which records the release is bound to, and whether they name the deployed commit;
4. who owns the escalation queue tonight, and the P1 SLA;
5. the command that rolls back to the previous version.

A team that can answer all five in 45 minutes has a release process. Most first sessions stall at question 2.

## Key takeaways

- Correct gates can compose into a wrong release; Phase 8 checks binding, not quality.
- Signatures say who approved; rules say what can never be approved.
- Literal true, no unknown keys, budgets with minimums, tier equal to the approved tier.
- Pin twice, with a single entry point.
- Outcome precedence: NO-GO > PRACTICE\_PASS > CONDITIONAL GO > GO.
- Operations ownership and an executable rollback plan are prerequisites of release.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch22.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Write a profile that is validly signed yet weakens a control. Which rule catches it?
2. **[C, 5 min]** Why is a *minimum* budget a security control?
3. **[C, 5 min]** A dossier contains an approved threat model for the previous commit. Which check fails, and why does it matter?
4. **[E, 5 min]** List the records required at T3 that are not required at T2, and say why each is needed.
5. **[E, 10 min]** Run a T2 profile against an approved tier of T3. What happens, and what should the team do?
6. **[P, 30 min]** Run the five-question "why is this allowed in production" session for one AI system.

## Further reading

_All links checked on 20 December 2026._

- Google, "Gemini image generation got it wrong. We'll do better.", 23 February 2024 (blog.google).
- NIST, *AI RMF 1.0*, MANAGE function (nist.gov/itl/ai-risk-management-framework).
- European Union, *Regulation (EU) 2024/1689 (AI Act)*, Article 50 (eur-lex.europa.eu).
- Google, *Site Reliability Engineering*, chapter on release engineering (sre.google/books).
