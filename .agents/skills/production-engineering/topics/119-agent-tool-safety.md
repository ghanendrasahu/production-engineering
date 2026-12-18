---
topic: 119
title: Agent Tool Safety
category: K
skill: production-engineering
status: stable
---

# 119 — Agent Tool Safety

## 1. Topic name and metadata

- **Number:** 119 of 121
- **Title:** Agent Tool Safety
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/119-agent-tool-safety.md`

## 2. What it is

Agent tool safety is the engineering of bounded, authorized, observable interfaces between a model-driven workflow and external actions or data.

## 3. Why it exists

An agent can select tools and arguments from untrusted context. If tools expose broad authority, a prompt mistake or injection can become data loss, unauthorized access, or an expensive loop.

## 4. The engineering problem it solves

The system needs useful automation while preserving least privilege, approval boundaries, idempotency, resource limits, and a way to stop or undo actions. The model proposes; application policy authorizes and executes.

## 5. How it works internally

A task receives a capability set and budget. The model emits a typed tool request. The policy layer validates identity, tool, arguments, tenant, resource, risk, and remaining budget. Low-risk calls execute in a sandbox; high-impact calls require confirmation. Results are typed and bounded before returning to the model.

## 6. Architecture and design principles

Expose narrow tools with explicit schemas rather than a generic shell or HTTP client. Use capability tokens scoped to one task and resource. Separate planning from execution, make writes idempotent, and use transaction or approval boundaries around irreversible actions.

## 7. When to use it

Use these controls for agents that search, update tickets, edit files, call APIs, send messages, run queries, or orchestrate deployment and operations.

## 8. When NOT to use it

Do not grant tools when a deterministic workflow is sufficient. Do not expose a broad administrator tool and rely on a system prompt to limit it.

**Alternatives:** fixed workflows, human-operated runbooks, read-only search, and narrowly scoped service endpoints.

## 9. Implementation strategies

Define tools as typed commands with explicit permission and risk metadata. Validate arguments, enforce resource scope, and record a decision before execution. Return a bounded result and stable error class.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Capability:
    tool: str
    resource_prefix: str
    can_write: bool

def allowed(cap: Capability, tool: str, resource: str, write: bool) -> bool:
    return cap.tool == tool and resource.startswith(cap.resource_prefix) and (not write or cap.can_write)
```

## 10. Production-grade implementation

**Scenario:** an incident assistant may read metrics and draft a remediation, but restarting a service requires an operator approval.

Issue a task-scoped capability containing allowed tools, resource selectors, expiry, tenant, and budget. Read tools execute in a restricted identity. A restart request becomes a proposed action with an idempotency key and approval record; the executor rechecks policy at execution time because the plan may be stale. All commands have deadlines, concurrency limits, and a kill switch.

Start with read-only tools, then add reversible writes, and finally high-impact actions behind approval. Roll back by disabling the tool capability or revoking task tokens; do not delete audit records.

## 11. Code examples (inline in section 9)

The capability helper illustrates scope checking only. Production authorization must also verify authenticated identity, expiration, policy version, resource existence, and the current state transition.

## 12. FastAPI integration where relevant

Expose each tool through an ordinary authenticated service endpoint with request and response models. Do not create a hidden endpoint that bypasses normal authorization because the caller is an internal agent.

```python
from pydantic import BaseModel, Field

class RestartRequest(BaseModel):
    service: str = Field(pattern=r"^[a-z][a-z0-9-]{0,62}$")
    reason: str = Field(min_length=1, max_length=500)
```

## 13. Distributed-system considerations

Task state and approvals need durable storage. Duplicate deliveries require idempotency keys; stale plans require state and version checks. Worker queues must be bounded, messages authenticated, and tool results correlated with the parent task and tenant.

## 14. AI/ML/LLM application examples where relevant

For a coding agent, expose repository-scoped file operations instead of unrestricted shell execution. For an operations agent, return metrics and proposed commands but require a human for production mutation until the action policy is proven.

## 15. Security considerations

Use least-privilege service identities, network egress controls, secret isolation, sandboxing, and approval for destructive or externally visible actions. Treat tool results as untrusted prompt content. Prevent confused-deputy behavior by binding every action to the initiating user and tenant.

## 16. Performance considerations

Policy checks should be local or low-latency, but must not be skipped for speed. Cache only immutable capability metadata and recheck mutable authorization at execution. Bound tool-result size to protect context and token budget.

## 17. Common mistakes

Generic shell or HTTP tools; trusting model-generated user IDs; approving a plan once and executing it later without revalidation; no expiration; no idempotency; returning entire database rows; and allowing an agent to approve its own action.

## 18. Anti-patterns

“Internal” tool endpoints without authentication create a privilege bypass. A prompt saying “do not delete production” is not a control. Automatic retries of non-idempotent writes can duplicate emails, charges, or deployments.

## 19. Monitoring and observability

Record tool proposals, policy decisions, approvals, executions, denials, failures, resource, actor, task ID, policy version, and idempotency key. Emit metrics for action rate, high-risk approvals, repeated denials, budget exhaustion, and kill-switch activation. Keep payloads redacted and access-controlled.

## 20. Testing strategies

Test unauthorized tools, cross-tenant resources, expired capabilities, stale approvals, duplicate delivery, malformed arguments, tool timeout, partial failure, prompt injection in results, and cancellation. Use a fake executor for destructive operations and verify no real side effect occurs in tests.

## 21. Deployment considerations

Ship tools disabled by default, enable read-only capabilities first, and canary by tenant. Version tool schemas and policies. Rollback revokes the capability or disables the tool router; queued high-impact actions must be rechecked and quarantined.

## 22. Production-readiness checklist

- [ ] Tools are narrow, typed, and allowlisted
- [ ] Identity, tenant, resource, and risk are revalidated at execution
- [ ] Capabilities expire and are task-scoped
- [ ] High-impact actions require independent approval
- [ ] Writes use idempotency and state checks
- [ ] Tool results are bounded and treated as untrusted
- [ ] Service identities use least privilege
- [ ] Every action has an audit record and trace ID
- [ ] Queues, loops, time, and budgets are bounded
- [ ] A tested kill switch revokes model actions

## 23. Troubleshooting guide

- **Unexpected action:** inspect proposal, capability, policy version, and execution recheck; revoke the tool before investigating further.
- **Duplicate side effect:** find the idempotency key and worker retry path; add a durable uniqueness constraint.
- **Approval bypass:** verify the executor rejects missing or stale approval records and that the agent cannot write approvals.
- **Context explosion:** inspect tool-result limits and pagination; return summaries or typed fields instead of raw records.

## 24. Further reading and authoritative references

- [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [AI engineering reference](../references/ai-engineering.md)

**Related topics in this library:** `#14 Idempotency`, `#20 Dead Letter Queues`, `#38 Distributed Locks`, `#51 Feature Flags`, `#67 Secrets Management`, `#68 IAM`, `#112 Prompt Injection`, `#118 LLM Output Validation & Guardrails`.
