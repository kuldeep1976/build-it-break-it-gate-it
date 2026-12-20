# Deployment and Infrastructure

**Learning objective.** Deploy an AI system so that its runtime enforces what the release profile approved: images pinned by digest, secrets by reference, one identity per agent, deny-by-default egress, every model call through a gateway with a spend cap, and a single entry point that checks the profile. By the end of the chapter you should be able to review a deployment manifest in 30 minutes and prove, with one blocked request, that its egress controls work.

**Before you start.** Read Chapters 4 (keys and cost), 7 (identity) and 22 (release profile). Familiarity with containers and Kubernetes concepts helps but is not required. Everything runs offline.

**What you will build.** A deployment linter that reads a service description and reports six classes of finding, and a corrected deployment for SYS-02 with its egress allow-list.

::: roadmap
**Level:** intermediate · **Time:** about 35 minutes reading, 20 minutes hands-on · **Prerequisites:** Chapters 4, 7 and 22.

1. Why deployment is where design decisions disappear
2. The six deployment controls D1–D6
3. The model gateway
4. Egress control for agents
5. A Kubernetes reference pattern
6. Cost controls are availability controls
7. Signing, residency and rollback
8. Hands-on: lint a bad deployment, fix it
:::

::: keyterms
- **Image digest**: the SHA-256 identifying an exact container image; tags can move, digests cannot.
- **Secret reference**: a pointer to a secret in a manager (resolved at run time), never the value.
- **Workload identity**: a platform-issued identity for a running workload (Chapter 7).
- **Egress**: outbound network traffic from a workload.
- **Deny by default**: block all egress except explicitly allowed destinations.
- **Model gateway**: a single internal service through which all model calls pass.
- **Admission policy**: a cluster rule that rejects non-compliant workloads at deploy time.
- **Denial of wallet**: an attack (or bug) that exhausts a budget rather than a server.
:::

::: realworld
**A database open to the internet, days after the world noticed.** In late January 2025, as the Chinese AI company DeepSeek drew global attention, Wiz Research scanned its external attack surface. It found a publicly accessible ClickHouse database on two DeepSeek hosts (on ports 8123 and 9000) with **no authentication**. Through ClickHouse's web interface, anyone could run SQL queries. A log table held more than a million entries, dating from 6 January 2025, containing chat history, API keys, back-end details and operational metadata, and the access allowed full control over database operations. Wiz ran only enumeration queries, disclosed the exposure immediately, and reported on 29 January that DeepSeek had promptly secured it.

The exposure had nothing to do with the model. It was a deployment default (a database reachable from the internet without authentication) holding exactly the data an AI service generates in volume: prompts, outputs and keys. Deployment controls are AI security controls.

*Source: Wiz Research, "Wiz Research Uncovers Exposed DeepSeek Database Leaking Sensitive Information, Including Chat History", 29 January 2025 (wiz.io/blog). Checked 20 December 2026.*
:::

## Why this matters

A perfect release gate is undone by a deployment that:

- pulls `:latest`, so what runs is not what was evaluated;
- reads an API key from a plain environment file baked into the image;
- shares one service account between agents;
- lets the agent reach any URL, so an injected instruction can exfiltrate to the open internet;
- calls the model provider directly, bypassing logging, spend caps and the allow-list;
- starts the agent with `python agent.py` instead of the profile-checking entry point.

Deployment is where design decisions become real or quietly disappear. The controls in this chapter are mostly classic infrastructure security; what is new is how directly each one maps to an AI risk.

## Core concepts

### The six deployment controls

| Control | Rule | AI risk it addresses |
|---|---|---|
| **D1 Image pinning** | Deploy by digest (`@sha256:...`), not by tag | What runs differs from what was evaluated |
| **D2 Secrets** | References to a secret manager, never literal values in env files or images | Keys in images end up in registries, logs and leaks (Chapter 4) |
| **D3 Workload identity** | One platform-issued identity per agent | Attribution, least privilege, revocation (Chapter 7) |
| **D4 Egress** | Deny by default; allow-list the gateway and named back ends | An injected agent cannot exfiltrate to the internet |
| **D5 Model gateway** | All model calls through one gateway with authentication, logging, a spend cap and a model allow-list | One place to enforce pins, budgets and redaction |
| **D6 Entry point** | The agent starts only through the profile-checking entry point | Closes the "run it directly" bypass (Chapter 22) |

### The model gateway

The gateway is the single most useful piece of AI infrastructure:

- **Authentication**: workloads call the gateway with their own identity; only the gateway holds provider keys.
- **Model allow-list**: only approved, pinned model IDs pass; a request for anything else is refused.
- **Allow-list and tripwire** (Chapter 12): the outbound payload check lives here, once, for every application.
- **Spend caps**: per workload and in total, per day and per month.
- **Logging**: model ID, caller identity, tokens, cost, latency, request ID, and decision outcomes; **not** prompt and completion content by default (Chapter 25).
- **Residency**: the gateway's region and its route to the provider match the residency ADR.

```{=latex}
\begin{center}
\begin{tikzpicture}[font=\sffamily\scriptsize]
  \draw[navy,dashed,rounded corners=4pt] (-1.5,-2.3) rectangle (7.3,1.7);
  \node[font=\sffamily\tiny\bfseries,text=navy,anchor=north west] at (-1.45,1.65) {Cluster: egress denied by default};
  \node[dk] (ag) at (0,0) {Agent pod\\\tiny SA: hr-reader-01\\image @sha256};
  \node[ok] (gw) at (3.4,0.9) {Model gateway\\\tiny auth, allow-list,\\cap, logs};
  \node[bx] (hr) at (3.4,-0.6) {HR API};
  \node[bx] (vdb) at (5.9,-0.6) {Vector DB};
  \node[bx] (sm) at (3.4,-1.7) {Secret manager\\\tiny via CSI driver};
  \node[hl] (prov) at (9.4,0.9) {Model provider};
  \node[hl] (www) at (9.4,-1.0) {Internet};
  \draw[ar] (ag) -- (gw); \draw[ar] (ag) -- (hr); \draw[ar] (ag.south east) -- (vdb.west); \draw[ar] (ag) |- (sm);
  \draw[ar] (gw) -- node[lb]{provider key only here} (prov);
  \draw[dar] (ag.east) to[bend right=12] node[lb,pos=0.7]{blocked} (www.west);
\end{tikzpicture}
\end{center}
```

::: figdesc
Figure: a deployment pattern. Inside a cluster where egress is denied by default, an agent pod runs with its own service account, hr-reader-01, and an image pinned by digest. It may reach only the model gateway (which handles authentication, the model allow-list, spend caps and logs), the HR API, the vector database and the secret manager through a CSI driver. Only the gateway holds the provider key and reaches the model provider. A dashed arrow from the agent to the internet is marked blocked.
:::

### Egress control for agents

Chapter 2's worst case is an agent that obeys injected text. Egress control limits what such an agent can reach, whatever it decides:

- **Deny all egress by default**, at the network layer (network policies, security groups, a proxy).
- **Allow-list by name**: the gateway, the specific internal APIs, the identity provider. Nothing else.
- **No wildcard domains** (`*.example.com` includes attacker-registered subdomains on shared hosting).
- **Tools that must reach the internet** (web browsing, fetching URLs) go through a dedicated fetch service with its own allow-list, size limits and logging, not from the agent pod directly.

Test it: from the agent's pod, try to reach an unapproved domain. A request that succeeds is a finding.

### A Kubernetes reference pattern

- One **service account per agent**, mapped to a cloud IAM role (workload identity).
- **Network policies** that deny egress except to the gateway and named services.
- **Secrets** from a CSI secrets driver or an external secrets operator; nothing in the image or the manifest.
- **Admission policies** that reject unpinned images, privileged pods, host networking and service accounts shared between agents.
- **Image signatures** verified at admission, so the cluster runs only what CI built.

The same properties apply on serverless platforms and virtual machines; only the mechanisms differ.

### Cost controls are availability controls

A looping agent, or an attacker who has found a way to trigger expensive calls, can exhaust a monthly budget in hours. When the budget is gone, the service stops: that is an availability incident. The gateway's spend caps and the agent budgets (Chapter 22) are your **denial-of-wallet** protection. Alert at 50% and 80% of a cap, and decide in advance what happens at 100%: degrade to manual mode, not silent failure.

::: tryit
For one AI workload you know, find out: can it reach the public internet directly? If you cannot get an answer quickly, the answer is probably yes.
:::

## Practical demonstration

### Step 1: Lint a bad deployment

```python
from solutions import ch23
ch23.q1_lint()
# {'bad': ['D1 hr-agent', 'D2 hr-agent', 'D3 hr-agent', 'D6 hr-agent', 'D4 hr-agent',
#          'D5 hr-agent', 'D5 gateway'],
#  'good': []}
```

The bad deployment pulls `:latest`, has a literal API key in its environment, uses a shared service account, starts with `python agent.py`, allows all egress, calls the model directly and has no spend cap. The corrected one is pinned by digest, references the gateway token from the secret manager, runs as `hr-reader-01`, starts through `run_with_profile`, allows egress only to four internal names, and routes model calls through a gateway capped at a monthly limit.

### The linter, annotated

From `code/aidlc/deploy.py`.

```python
SECRETISH = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.I)

def lint(d: dict) -> list[str]:
    f = []
    for svc in d["services"]:
        n = svc["name"]
        if not re.search(r"@sha256:[0-9a-f]{64}$", svc["image"]):               # (1) D1
            f.append(f"D1 {n}: image not pinned by digest")
        for k, v in svc.get("env", {}).items():
            if SECRETISH.search(k) and not str(v).startswith("secretref:"):     # (2) D2
                f.append(f"D2 {n}: {k} is a literal secret; use a secret-manager reference")
        if svc.get("kind") == "agent":
            if not svc.get("workload_identity") or \
                    svc["workload_identity"] in d.get("shared_identities", []):  # (3) D3
                f.append(f"D3 {n}: needs its own workload identity")
            if svc.get("entrypoint") != "run_with_profile":                     # (4) D6
                f.append(f"D6 {n}: must start through the profile-checking entry point")
        eg = svc.get("egress", "all")
        if eg == "all" or "*" in eg:                                            # (5) D4
            f.append(f"D4 {n}: egress must be deny-by-default with an allow-list")
        if svc.get("calls_model") and svc.get("model_route") != "gateway":      # (6) D5
            f.append(f"D5 {n}: model calls must go through the gateway")
    gw = d.get("gateway", {})
    if any(s.get("calls_model") for s in d["services"]) and not gw.get("monthly_cap_usd"):
        f.append("D5 gateway: no spend cap")                                    # (7)
    return f
```

1. **D1**: the image reference must end in a full SHA-256 digest.
2. **D2**: any environment variable whose name looks like a secret must be a reference, not a value. (Pair this with secret scanning of images; a name check cannot catch everything.)
3. **D3**: an agent needs its own identity, not one listed as shared.
4. **D6**: agents start only through the profile-checking entry point.
5. **D4**: missing egress settings default to "all", which is a finding: deny by default must be explicit.
6. **D5**: model calls must route through the gateway.
7. **D5**: the gateway must have a spend cap if anything calls a model.

::: troubleshoot
- **D1 on an image you pinned**: check the digest is the full 64 hex characters after `@sha256:`, with no tag after it.
- **D2 on a variable that is not a secret** (for example `TOKEN_LIMIT`): rename it, or record an accepted exception; do not weaken the pattern globally.
- **D4 when you set an allow-list**: a single `*` entry anywhere in the list counts as allow-all.
:::

## Common mistakes

| Mistake | Why it is a problem | Do this instead |
|---|---|---|
| Deploying by tag | What runs differs from what was evaluated | Pin by digest; verify signatures |
| API keys in env files or images | Leaks via registries, logs and dumps | Secret manager references; provider keys only in the gateway |
| Shared service accounts | No attribution; one revocation stops all | One identity per agent |
| Open egress | Injected agents can exfiltrate | Deny by default; named allow-list |
| Direct calls to the provider | No caps, no logs, no model allow-list | Everything through the gateway |
| Internal data stores reachable from the internet | The DeepSeek pattern | Private networking; authentication on every store |
| No spend cap | Denial of wallet becomes an outage | Caps with alerts and a defined degraded mode |

## Security, privacy and governance

- **Signing.** Build provenance and image signatures let the cluster verify what it runs (Chapter 31).
- **Data residency.** The gateway's region and the provider's processing region must match the P3 residency ADR (Chapter 13).
- **Rollback.** Keep the rollback plan executable: the previous digest, profile and grants pinned and ready (Chapter 22).
- **Logs are data stores.** Gateway and application logs go in the P4 inventory, with retention and access control (Chapter 14).
- **Frameworks.** Classic controls apply directly: CIS Benchmarks for Kubernetes, NIST SP 800-190 (container security), ISO/IEC 27001 Annex A network and configuration controls.

**Running example.** SYS-01A runs as one pod with service account `triage-agent-01`. Egress is allowed only to the model gateway, the CVE feed proxy and the ticket system. The image is pinned by digest, and the gateway caps spend at a monthly limit agreed in P2, alerting at 50% and 80%. During the deployment review, a test request from the pod to an external paste site is blocked by the network policy, and the block is recorded as evidence.

::: foryou
**CISO or DPO:** ask for proof that AI workloads cannot reach the internet directly and that all model calls go through a gateway with caps. **Security architect:** build the gateway and the admission policies once for every AI team; it is the cheapest control with the widest coverage. **Engineer:** run the linter in CI on every manifest change, and test egress from the pod before release. **Auditor:** sample a running agent, compare its image digest with the release record, and attempt one blocked egress request.
:::

## Enterprise use case

**Deployment review (30 minutes).** Open the manifests and check D1–D6 line by line. Then, from the agent's pod, try one request to an unapproved domain and one direct call to the model provider. Both should fail. A review that ends with two blocked requests is evidence; a review that ends with a checked list is a claim.

## Key takeaways

- Deployment is where design decisions become real or quietly disappear.
- Pin by digest; secrets by reference; one identity per agent.
- Deny egress by default and route every model call through a gateway that holds the provider keys.
- Spend caps are availability controls against denial of wallet.
- The profile-checking entry point is the only door; test egress with a real blocked request.

## Practical questions

_Labels: **[C]** concept check, **[E]** hands-on exercise, **[D]** design, **[P]** practice in your own environment. Worked solutions for exercises are in `code/solutions/ch23.py`; answers and hints are in Appendix D._

1. **[E, 10 min]** Run `deploy.lint` on the bad deployment, then on a manifest you have. Which findings appear first?
2. **[D, 10 min]** Design the egress allow-list for SYS-02.
3. **[C, 10 min]** What should the gateway log, and what should it never log?
4. **[C, 5 min]** Why is a spend cap a security control?
5. **[D, 15 min]** An agent needs to fetch public web pages. Design how it does so without having open egress.
6. **[P, 20 min]** From one AI workload in your environment, attempt a request to an unapproved domain. Record the result.

## Further reading

_All links checked on 20 December 2026._

- Wiz Research, "Wiz Research Uncovers Exposed DeepSeek Database Leaking Sensitive Information, Including Chat History", 29 January 2025 (wiz.io/blog).
- NIST SP 800-190, *Application Container Security Guide* (csrc.nist.gov).
- Kubernetes documentation, *Network Policies* and *Pod Security Standards* (kubernetes.io).
- CIS, *Kubernetes Benchmark* (cisecurity.org).
