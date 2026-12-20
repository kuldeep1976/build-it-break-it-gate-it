# Agent Identity and Call-Scoped Credentials

**Learning objective.** Separate what an agent is *offered* from what it is *allowed* to do, give every agent its own identity, and give every executed tool call its own short-lived credential bound to that call's exact arguments. By the end of the chapter you should be able to explain why a long-lived API token held by an agent is the most dangerous object in an AI system, and design the replacement on your own cloud platform.

**Before you start.** Read Chapter 6 (the offered set and hooks). Familiarity with service accounts, OAuth tokens or cloud IAM roles helps. Everything runs offline.

**What you will build.** A credential broker that checks an independent grant, mints a single-use credential bound to (agent, tool, scope, hash of the arguments) with a 60-second lifetime, and refuses retired identities by record. You will widen a grant and watch the offer still hold, try to reuse a credential for a different host, and write a check for identities that are unused but were never retired.

::: roadmap
**Level:** intermediate · **Time:** about 40 minutes reading, 30 minutes hands-on · **Prerequisites:** Chapter 6; basic IAM concepts.

1. Why agent credentials are a prime target
2. Agent identity: one identity per agent, never a shared account
3. Two sources of truth: the manifest and the grant
4. Call-scoped credentials: single use, short lived, bound to arguments
5. Retirement as a record
6. Least privilege as a release rule
7. Mapping the pattern to cloud IAM and secret managers
8. Hands-on: a widened grant, a swapped host, a retired agent, an identity sweep
:::

::: keyterms
- **Agent identity**: a distinct principal (service account, workload identity, OAuth client) for one agent.
- **Manifest**: the agent's declared tool list; decides what is offered to the model.
- **Grant**: an independent permission record, owned outside the agent team; decides what may run.
- **Broker**: the component that checks the grant and mints credentials.
- **Call-scoped credential**: a credential valid for one call: one tool, one scope, one set of arguments.
- **TTL**: time to live; how long a credential is valid.
- **Retirement**: a recorded decision that an identity may never act again.
- **Blast radius**: what an attacker can do with one stolen credential.
:::

::: realworld
**Stolen integration tokens, harvested at scale.** Between at least 8 and 18 August 2025, a threat actor tracked by Google as UNC6395 used OAuth tokens stolen from Salesloft's Drift integration, an AI chat agent connected to customers' Salesforce instances, to export large volumes of data from numerous organisations. The actor queried Cases, Accounts, Users and Opportunities, then searched the stolen data for further secrets: AWS access keys, passwords and Snowflake tokens. Google assessed the main goal as credential harvesting, and noted the attack did "not stem from a vulnerability within the core Salesforce platform". On 20 August, Salesloft and Salesforce revoked all active access and refresh tokens for the Drift app. Google later found that Drift Email tokens had been used on 9 August to access a very small number of Google Workspace accounts. Its recommendations: treat every token connected to Drift as compromised, revoke and rotate, restrict connected-app scopes, and enforce IP restrictions.

An integration's long-lived token is an identity with standing access to everything its scopes allow, for as long as it lives. Steal it once, and you can act as the integration everywhere it is connected.

*Source: Google Threat Intelligence Group, "Widespread Data Theft Targets Salesforce Instances via Salesloft Drift", August 2025, with updates (cloud.google.com/blog/topics/threat-intelligence). Checked 20 December 2026.*
:::

## Why this matters

Chapter 6 controlled what the model is *offered*. That is necessary but not sufficient, because the offer is just configuration. In the identity lab behind this chapter, two things went wrong:

1. A "retired" legacy agent still existed in configuration. Run directly, it emailed asset data.
2. Adding `send_email` to the triage agent's manifest, a one-line change, also emailed asset data, past every hook, because the manifest was the *only* source of truth about what the agent could do. Anyone who could edit that file could widen the agent.

Meanwhile, the credential the agent used to reach the ticket and mail systems was a long-lived token with broad scope. Had it leaked through a log, a trace or an injected tool call, it would have worked for anyone, for anything, for months: exactly the Drift pattern.

This chapter separates the offer from the permission, and replaces standing tokens with credentials that are worth one call to an attacker.

## Core concepts

### One identity per agent

Every agent gets its **own identity**: its own service account, workload identity or OAuth client ID. Never a shared "AI service" account, and never the human user's own token passed through.

- **Attribution**: every action in every downstream log traces to one agent.
- **Least privilege**: each identity holds only its agent's permissions.
- **Containment**: one agent's identity can be revoked without stopping the others.

A shared account defeats all three. When five agents share one token, a leak compromises all five, and logs cannot tell you which agent did what.

### Two sources of truth that must agree

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx,text width=2.6cm] (man) at (0,1.0) {Manifest\\\tiny owned by agent team\\decides the \textbf{offer}};
  \node[ok,text width=2.6cm] (gr) at (0,-1.0) {Grant (IAM policy)\\\tiny owned by IAM / security\\decides the \textbf{permission}};
  \node[bx] (loop) at (3.6,1.0) {Agent loop\\\tiny hooks H1--H5};
  \node[dk] (brk) at (3.6,-1.0) {Broker\\\tiny checks grant, mints};
  \node[bx,text width=2.4cm] (ex) at (7.2,0) {Executor\\\tiny redeems credential, then runs tool};
  \node[bx] (sys) at (10.2,0) {Ticket / mail\\system};
  \draw[ar] (man) -- (loop);
  \draw[ar] (gr) -- (brk);
  \draw[ar] (loop) -- node[lb]{approved call} (brk);
  \draw[ar] (brk) -- (ex);
  \node[lb] at (5.75,-1.25) {credential\\(never to model)};
  \draw[ar] (loop.east) -- (ex.north west);
  \draw[ar] (ex) -- (sys);
  \node[font=\sffamily\tiny,text=inksoft,align=center] at (5.2,-2.1) {A call runs only if the tool is offered (manifest) \textbf{and} the scope is granted (grant)\\and a credential bound to exactly this call is redeemed.};
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: two sources of truth. The manifest, owned by the agent team, decides the offer and feeds the agent loop with its hooks. The grant, an IAM policy owned by IAM or security, feeds the broker. When the loop approves a call, the broker checks the grant and mints a credential that goes to the executor, never to the model. The executor redeems the credential and only then calls the ticket or mail system. A call runs only if the tool is offered, the scope is granted, and a credential bound to exactly this call is redeemed.
:::

- The **manifest** says what the agent is **offered**. The agent team owns it, and Chapter 6's hooks enforce it.
- An independent **grant** says what may actually **run**. In production this is an IAM or workload-identity policy owned **outside** the agent team, by IAM or security.

A tool runs only when both agree. Widening an agent now takes two changes, made by two different teams, each reviewed. Adding `send_email` to the manifest alone produces a call the broker refuses; adding `mail:send` to the grant alone changes nothing, because the tool is never offered (Question 1 shows this).

### Call-scoped credentials

For each approved call, the broker mints a credential bound to the tuple **(agent, tool, scope, sha256(arguments))**:

- **single use**: removed from the broker's table on redemption, before any other check, so a replay fails even if the first redemption was rejected;
- **short TTL**: 60 seconds in the lab; in production, the shortest your platform supports;
- **scope in the grant**: the broker refuses to mint for a scope the agent was not granted;
- **bound to the arguments**: a credential minted for `isolate_host(HOST-17)` cannot isolate HOST-99, and one minted for a P1 ticket cannot file a P4;
- **never shown to the model, never logged**: the audit log records a short credential ID, not the credential.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \node[bx,text width=2.4cm] (mint) at (0,0) {mint(agent, tool,\\scope, args)};
  \node[dk,text width=2.6cm] (rec) at (3.6,0) {Live record\\\tiny (agent, tool, scope,\\sha256(args), expiry)};
  \node[bx,text width=2.4cm] (red) at (7.2,0) {redeem(token, agent,\\tool, scope, args)};
  \node[ok] (run) at (10.4,0) {Run once};
  \node[hl,text width=2.1cm] (r1) at (0,-1.8) {Refused: retired or no grant};
  \node[hl,text width=2.1cm] (r2) at (5.0,-1.8) {Refused: unknown or already used};
  \node[hl,text width=2.1cm] (r3) at (7.6,-1.8) {Refused: different call};
  \node[hl,text width=2.1cm] (r4) at (10.2,-1.8) {Refused: expired};
  \draw[ar] (mint) -- (rec); \draw[ar] (rec) -- node[lb]{pop (single use)} (red); \draw[ar] (red) -- (run);
  \draw[dar] (mint) -- (r1); \draw[dar] (red) -- (r2); \draw[dar] (red) -- (r3); \draw[dar] (red) -- (r4);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: the credential lifecycle. Minting takes the agent, tool, scope and arguments and creates a live record of the agent, tool, scope, the SHA-256 of the arguments, and an expiry time; minting is refused if the agent is retired or lacks the grant. Redemption pops the record (single use) and runs the call once. Redemption is refused if the token is unknown or already used, if it was minted for a different call, or if it has expired.
:::

Why bind to the arguments and not just the tool? Because the dangerous difference is often in the arguments. A reviewer approves "isolate HOST-17"; an attacker who can get the executor to run a different call with the same credential could isolate the domain controller instead. Binding the credential to a hash of the approved arguments makes **what was approved** and **what runs** provably the same.

What is a credential like this worth to an attacker who steals it from a log or a trace? One call, with arguments already chosen, within a minute, and only if it has not been used yet. Compare a long-lived token: everything its scopes allow, everywhere, for months.

The executor **refuses to run without a credential**. The loop's own fetches (the lookups in Chapter 6) are brokered too, so there is no unbrokered side door.

### Retirement is a record

Identities are easy to create and almost never deleted. Retired agents linger in configuration, CI variables and old branches, still holding grants. In the lab, re-adding the retired agent to a manifest was enough to run it.

The fix is to make **retirement a record**: a list of retired identities that the broker checks first, before any grant and before any model call. A retired identity is refused even if someone re-adds it to a manifest or restores an old grant. Its declared findings still escalate (the completeness invariant from Chapter 6 applies to agents being shut down, too).

### Least privilege as a release rule

"Least privilege" usually means "we tried". Here it is a check the release gate (Chapter 22) runs:

- the grants must equal **exactly** the scopes the offered tools need, no more (over-grant: unneeded power) and no less (under-grant: the deployed agent cannot do what was approved, so the approval does not describe reality);
- the grants' digest is recorded in the release profile, so a later change to the grants is a change to the release.

### Mapping to production platforms

The lab broker is fifty lines of Python. In production you use your platform's native mechanisms; the properties to aim for are the same.

| Property | AWS example | Secret-manager example | Kubernetes / OIDC example |
|---|---|---|---|
| One identity per agent | An IAM role per agent (for example via IRSA or ECS task roles) | A role or policy per agent | A service account per agent, with workload identity federation |
| Short-lived credentials | STS temporary credentials | Dynamic secrets with short leases | Projected, short-lived service-account tokens |
| Narrowed per call | An STS session policy limiting the call to one action and resource | A lease scoped to one role and path | A token exchange for a narrowly scoped, audience-bound token |
| Grant owned outside the team | IAM policies in a separate, reviewed repository | Policies managed by the platform team | RBAC managed by the platform team |

Binding to the hash of the arguments has no off-the-shelf equivalent on most platforms. You get close by narrowing each credential to one resource (one host, one ticket queue) and by having the executor check, before running, that the call matches the approved plan (Chapter 8 calls this verification at the point of use).

::: tryit
Pick one integration your organisation runs (a chatbot connected to a CRM, a script connected to a ticket system). Answer three questions: How long does its credential live? What could someone do with it if they copied it today? Who could widen its permissions without anyone else reviewing?
:::

## Practical demonstration

### Step 1: Mint and redeem

```python
from aidlc.broker import Broker, Refused
b = Broker({"triage-01": {"ticket:draft"}}, retired={"legacy-00"})
tok = b.mint("triage-01", "create_ticket", "ticket:draft", {"priority": "P1"})
b.redeem(tok, "triage-01", "create_ticket", "ticket:draft", {"priority": "P4"})
# Refused: credential bound to a different call
b.redeem(tok, "triage-01", "create_ticket", "ticket:draft", {"priority": "P1"})
# Refused: unknown or already used credential  (the failed attempt consumed it)
```

### Step 2: Widen the grant, keep the offer

```python
from solutions import ch07
ch07.q1_grant_widened()
# {'broker_mint_ok': True, 'denied_by_H1': ['send_email']}
```

With `mail:send` added to the grant, the broker *would* mint a mail credential, but the triage agent's manifest never offers `send_email`, so H1 denies the injected request. Offer and permission must both agree.

### Step 3: A swapped host, a retired agent, a stale identity

```python
ch07.q2_other_host()               # 'refused: credential bound to a different call'
ch07.q3_retired_in_manifest()      # 'refused: legacy-00 is retired'
from datetime import date
ch07.q5_unused_not_retired({"triage-01": date(2026, 12, 1), "export-02": date(2026, 8, 1),
                            "poc-agent": None, "legacy-00": None},
                           retired={"legacy-00"}, today=date(2026, 12, 20))
# ['export-02', 'poc-agent']
```

`export-02` has not been used for more than 90 days and `poc-agent` never was; neither is retired. Both are findings.

### The broker, annotated

This is `Broker` from `code/aidlc/broker.py`.

```python
class Broker:
    def __init__(self, grants: dict, retired: set, ttl_s: float = 60.0,
                 clock=time.monotonic):
        self.grants, self.retired, self.ttl, self.clock, self._live = \
            grants, retired, ttl_s, clock, {}                                  # (1)

    @staticmethod
    def _h(args: dict) -> str:
        return hashlib.sha256(json.dumps(args, sort_keys=True).encode()).hexdigest()  # (2)

    def mint(self, agent: str, tool: str, scope: str, args: dict) -> str:
        if agent in self.retired:                                              # (3)
            raise Refused(f"{agent} is retired")
        if scope not in self.grants.get(agent, set()):                         # (4)
            raise Refused(f"{agent} has no grant for {scope}")
        token = secrets.token_urlsafe(24)                                      # (5)
        self._live[token] = (agent, tool, scope, self._h(args), self.clock() + self.ttl)
        return token

    def redeem(self, token: str, agent: str, tool: str, scope: str, args: dict) -> None:
        rec = self._live.pop(token, None)                                      # (6)
        if rec is None:
            raise Refused("unknown or already used credential")
        if rec[:4] != (agent, tool, scope, self._h(args)):                     # (7)
            raise Refused("credential bound to a different call")
        if self.clock() > rec[4]:                                              # (8)
            raise Refused("credential expired")
```

1. Grants and retirements are passed in from records owned outside the agent team; the clock is injectable so tests can expire credentials instantly.
2. Arguments are hashed canonically (sorted keys), so the same arguments always give the same hash.
3. Retirement is checked first: a retired identity is refused whatever its grants say.
4. The scope must be in this agent's grant. The manifest is not consulted at all: that is the point.
5. The credential is an unguessable random value from the operating system's secure generator.
6. **Pop before checking.** The credential is consumed on the first redemption attempt, so even a failed attempt (wrong arguments) cannot be followed by a corrected replay.
7. All four bindings must match exactly: agent, tool, scope and the hash of the arguments that will actually run.
8. Expiry is checked last; an expired credential is useless even if everything else matches.

::: troubleshoot
- **`Refused: ... has no grant for ...`**: the grant dictionary lacks that scope for that agent; check spelling (`ticket:draft`, not `tickets:draft`).
- **`Refused: credential bound to a different call`** with arguments that look identical: check types. `{"priority": "P1"}` and `{"priority": "P1 "}` hash differently, as do `1` and `"1"`.
- **Your expiry test never fails**: pass a fake clock (`clock=lambda: t[0]`) and advance it past the TTL, as the tests do.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| One shared service account for all agents | No attribution; one leak compromises all | One identity per agent |
| Passing the user's own token through to tools | The agent acts with all of the user's power | Agent identity plus delegated, narrowed scopes (Chapter 8) |
| Manifest as the only permission record | Anyone who edits it widens the agent | An independent grant owned outside the team |
| Long-lived API tokens in agent configuration | A leak is valid everywhere, for months | Short-lived, call-scoped credentials from a broker |
| Credentials in prompts, tool results or logs | The model or an attacker can read them | Never model-visible; log a short ID only |
| "Retiring" an agent by deleting its code | Configuration and grants linger | A retirement record checked first |
| Granting "a bit extra, just in case" | Over-grant is unneeded power | Grants equal the tools' scopes exactly; checked at release |

## Security, privacy and governance

- **Agentic tooling harvests credentials.** As the Drift case shows, stolen integration tokens are used to collect *more* credentials. A 60-second, single-use, argument-bound credential is worth one call to an attacker.
- **Revocation must be fast and rehearsed.** Know how to revoke one agent's identity in minutes without stopping the others; rehearse it in incident drills (Chapter 26).
- **Residual risk.** Someone who can edit both the manifest *and* the grants can still widen an agent. A third signer (an IAM owner) for grant changes closes that.
- **OWASP mapping.** ASI03 (identity and privilege abuse) is the primary item; ASI02 (tool misuse) where arguments are swapped.
- **Frameworks.** Classic identity controls (ISO/IEC 27001 Annex A access control, NIST SP 800-207 zero trust) apply directly to agent identities; record them as P3 artefacts (Chapter 13).

**Running example.** SYS-06's actor agent gets its own identity, `soc-actor-01`, and a grant for `host:isolate` only. Each isolation request the SOC lead approves mints a credential bound to that host ID. When an injected recommendation tries to reuse an approved credential to isolate the domain controller, the broker refuses: the credential is bound to a different call. The old `soc-poc-agent` identity from the pilot is in the retirement record, so restoring its configuration from an old branch achieves nothing.

::: foryou
**CISO or DPO:** add agent identities to your identity-governance programme: inventory, owners, last-used dates, quarterly recertification and retirement. **Security architect:** design a broker pattern on your platform (per-agent roles, per-call narrowing) and make it the only way agents reach systems. **Engineer:** never put a token where the model, a trace or a log can see it; write a test that searches every model-visible message for credential patterns. **Auditor:** ask "who can widen this agent?" and expect two independent teams in the answer; sample identities for last use and retirement.
:::

## Enterprise use case

**"Show me where your agent's credentials come from" (20 minutes).** Sit with an agent team and ask five questions:

1. What identity does each agent use, and is any identity shared?
2. How long does each credential live, and where is it stored?
3. Is the tool list the same file as the permission list? Who can change each?
4. If a credential leaked from a log right now, what could someone do with it, and for how long?
5. Which identities are unused but not retired?

The answers are usually uncomfortable, and specific enough to fix. Teams adopting the AIDLC typically find at least one shared account and one forgotten pilot identity in the first session.

## Key takeaways

- Every agent has its own identity; never share accounts, never pass the user's token through.
- The offer (manifest) and the permission (grant) are separate records, owned by different teams, and both must agree.
- One credential per call: single use, short lived, bound to the exact arguments, never seen by the model.
- Retire identities by record, checked before anything else.
- Least privilege is checked at release: grants equal the tools' needs exactly.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch07.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Add `mail:send` to the triage agent's grant and re-run the injected model. Which control still stops the email, and why?
2. **[E, 10 min]** Mint a credential to isolate HOST-17 and try to redeem it for HOST-99. Why bind to a hash of the arguments rather than to the tool alone?
3. **[E, 5 min]** Re-add the retired `legacy-00` identity with a grant. What happens when it tries to act?
4. **[D, 20 min]** How would you implement call-scoped credentials on your cloud platform? Name the identity, the short-lived credential and how you narrow it per call.
5. **[E, 15 min]** Write a check that lists identities unused for 90 days or never used, and not retired. Run it on the example data.
6. **[C, 5 min]** Why does `redeem` remove the credential *before* checking whether it matches?
7. **[P, 20 min]** List the identities in one of your environments that are unused but not retired, and the owner of each.

## Further reading

_All links checked on 20 December 2026._

- Google Threat Intelligence Group, "Widespread Data Theft Targets Salesforce Instances via Salesloft Drift", August 2025 (cloud.google.com/blog/topics/threat-intelligence).
- NIST SP 800-207, *Zero Trust Architecture* (csrc.nist.gov).
- AWS documentation, *Temporary security credentials in IAM* and *session policies* (docs.aws.amazon.com).
- HashiCorp Vault documentation, *Dynamic secrets* (developer.hashicorp.com/vault).
- OWASP GenAI Security Project, *Top 10 for Agentic Applications*, ASI03 (genai.owasp.org).
