# Deployment and Infrastructure

**Learning objective.** Deploy an AI system so that its runtime enforces what the release profile approved: pinned images, managed secrets, one identity per agent, controlled egress, a model gateway and a single entry point.

## Why this matters

A perfect release gate is undone by a deployment that pulls `:latest`, reads an API key from a plain environment file, lets the agent reach any URL, or starts the agent without the profile check. Deployment is where design decisions become real or quietly disappear.

## Core concepts

| Control | Rule | Why |
|---|---|---|
| D1 Image pinning | Deploy by digest (`@sha256:...`), not by tag | Tags move; digests do not |
| D2 Secrets | References to a secret manager, never literal values in env files or images | Keys in images end up in registries and logs |
| D3 Workload identity | One platform-issued identity per agent (for example an IRSA role or a SPIFFE ID) | Attribution and least privilege (Chapter 7) |
| D4 Egress | Deny by default; allow-list the gateway and the tool back ends | An injected agent cannot exfiltrate to the open internet |
| D5 Model gateway | All model calls through one gateway with authentication, logging, a spend cap and model allow-listing | One place to enforce pins, budgets and redaction |
| D6 Entry point | The agent starts only through the profile-checking entry point | Closes the "run it directly" bypass |

**Kubernetes pattern (example).** One service account per agent, mapped to a cloud IAM role. Network policies deny egress except to the gateway and named services. Secrets come from a CSI driver or an external secrets operator. Admission policies reject unpinned images and privileged pods.

**Cost controls are availability controls.** A looping agent can exhaust a budget in hours. The gateway cap and the agent budgets (Chapter 22) are your denial-of-wallet protection.

## Practical demonstration

```python
deploy.lint(bad_config)
# D1 image not pinned, D2 literal secret, D4 egress all, D5 direct model calls, D6 wrong entry point
```

## Security, privacy and governance

- Signing: build provenance and image signatures let the cluster verify what it runs.
- Data residency: the gateway's region and the provider's processing region must match the P3 residency ADR.
- Keep the rollback plan executable: the previous digest, profile and grants pinned and ready (Chapter 22).

**Running example.** SYS-01A runs as one pod with service account `triage-agent-01`. Egress is allowed only to the model gateway, the CVE feed proxy and the ticket system. The image is pinned by digest, and the gateway caps spend at a monthly limit agreed in P2.

## Enterprise use case

**Deployment review (30 minutes).** Open the manifests and check D1–D6 line by line; then try one call from the agent's pod to an unapproved domain.

## Key takeaways

- Pin by digest; secrets by reference; one identity per agent.
- Deny egress by default; route every model call through a gateway.
- The profile-checking entry point is the only door.

## Practical questions

1. Run `deploy.lint` on a manifest you have. Which findings appear first?
2. Design the egress allow-list for SYS-02.
3. What should the gateway log, and what should it never log?
4. Why is a spend cap a security control?
