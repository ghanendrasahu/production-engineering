---
topic: 117
title: LLM Cost & Token Budgets
category: K
skill: production-engineering
status: stable
---

# 117 — LLM Cost & Token Budgets

## 1. Topic name and metadata

- **Number:** 117 of 121
- **Title:** LLM Cost & Token Budgets
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/117-llm-cost-and-token-budgets.md`

## 2. What it is

A token budget bounds the input, output, time, and spend a model request or workflow may consume. Cost controls combine budgets with quotas, routing, caching, and graceful degradation.

## 3. Why it exists

LLM usage is variable and often multiply nested: an agent can make several calls, retrieve large context, and retry. Without a budget, one request can create an unbounded bill or exhaust shared capacity.

## 4. The engineering problem it solves

Teams need predictable unit economics without silently harming quality or availability. The control must account for provider pricing, model choice, cached tokens, tool calls, concurrency, and tenant fairness.

## 5. How it works internally

A request receives a deadline and budget context. Before each model or tool call, the service estimates remaining input and output allowance, reserves quota, and rejects or degrades when the allowance is insufficient. Usage is recorded from provider responses and reconciled against invoices or usage exports.

## 6. Architecture and design principles

Budgets are server-owned, hierarchical, and monotonic: global, tenant, request, and step budgets cannot be increased by model output. Prefer a hard maximum for safety and a soft target for optimization. Make cost attribution explicit and keep pricing configuration versioned.

## 7. When to use it

Use token and spend budgets for public LLM APIs, multi-tenant applications, autonomous agents, batch generation, and any service with a finite provider quota.

## 8. When NOT to use it

Do not build complex accounting for a deterministic local model with fixed bounded work unless capacity is shared. Do not use budget rejection as a replacement for rate limiting or concurrency control.

**Alternatives:** fixed response limits, queue admission control, a smaller model, or a precomputed response.

## 9. Implementation strategies

Carry a budget object through every step, reserve before calling a provider, and record actual usage after the response. Use provider-specific price tables and reject unknown pricing rather than reporting a false zero.

```python
from dataclasses import dataclass

@dataclass
class Budget:
    input_tokens: int
    output_tokens: int
    cents: int

    def reserve(self, input_tokens: int, output_tokens: int, cents: int) -> None:
        if input_tokens > self.input_tokens or output_tokens > self.output_tokens or cents > self.cents:
            raise RuntimeError("LLM budget exhausted")
        self.input_tokens -= input_tokens
        self.output_tokens -= output_tokens
        self.cents -= cents
```

## 10. Production-grade implementation

**Scenario:** an agent may search, summarize, and draft a response, with a per-request cap and per-tenant monthly quota.

Create a request budget at admission, pass it to the orchestrator, and reserve for every model call using conservative estimates. Set maximum context and completion tokens, a maximum number of tool steps, and a wall-clock deadline. If the budget is nearly exhausted, switch to a cheaper model or return a concise answer with an explicit limitation. Persist usage asynchronously but make admission fail closed when the quota store is unavailable for high-cost operations.

Roll out budget enforcement in observe-only mode, compare estimated and actual usage, then enforce by tenant. Keep a kill switch only for lowering limits; raising limits requires an audited configuration change.

## 11. Code examples (inline in section 9)

The budget example demonstrates local monotonic accounting. In a distributed service, reservations need a durable atomic quota store or a deliberately conservative per-worker allocation.

## 12. FastAPI integration where relevant

Authenticate the tenant before selecting a quota, validate request size, and create a request budget in the service layer. Expose usage headers or a structured usage field without revealing another tenant's quota state.

## 13. Distributed-system considerations

Quota reservations must tolerate retries and duplicate request IDs. Use an idempotency key for admission, expire abandoned reservations, and coordinate concurrent workers through an atomic store. A provider timeout may have consumed tokens, so retry decisions must include uncertainty and remaining budget.

## 14. AI/ML/LLM application examples where relevant

For RAG, budget retrieval context separately from generation output. For agents, allocate a total workflow budget and child step budgets; never let a tool return a value that increases the remaining allowance.

## 15. Security considerations

Do not trust client-supplied model, token, or quota fields. Protect usage records and tenant billing identifiers, cap abuse through authentication and rate limiting, and redact prompts from cost logs. A low-cost model can still access sensitive tools, so cost and authorization remain separate controls.

## 16. Performance considerations

Token counting can add latency and may differ from provider billing. Use conservative local estimates for admission and authoritative response usage for reconciliation. Cache safe prompts and retrieval results, but include cache-hit and stale-data effects in cost and quality analysis.

## 17. Common mistakes

Counting requests instead of tokens; ignoring tool and retrieval tokens; allowing unlimited retries; setting only an average budget; failing to account for provider price changes; and recording usage after returning success without a reconciliation path.

## 18. Anti-patterns

An agent with a global budget but no per-step limit can spend everything in one pathological call. A client-visible `max_tokens` field treated as the quota is not enforcement. Silent truncation can create incorrect answers while appearing cost-efficient.

## 19. Monitoring and observability

Track input and output tokens, estimated and billed cost, cost per successful task, budget rejection, degradation path, provider/model, cache hit, tool-step count, and quota reservation failures. Alert on spend rate, tenant outliers, reconciliation drift, and unexpected model routing.

## 20. Testing strategies

Test exact boundary reservations, concurrent requests, duplicate admission, timeout-after-charge, provider price changes, missing usage fields, nested agents, and degraded responses. Run load tests with realistic token distributions rather than average prompt sizes alone.

## 21. Deployment considerations

Version pricing tables and quota configuration. Shadow accounting before enforcement, canary by tenant, and use feature flags for fallback models. Roll back by disabling a new routing rule or restoring the previous quota configuration while preserving lower emergency caps.

## 22. Production-readiness checklist

- [ ] Budgets are server-owned and hierarchical
- [ ] Input, output, tool steps, and wall time are bounded
- [ ] Admission and reservations are idempotent
- [ ] Provider usage is reconciled with estimates
- [ ] Pricing and quota configuration is versioned
- [ ] Provider retries respect remaining budget
- [ ] Degradation behavior is explicit and tested
- [ ] Tenant cost attribution is observable
- [ ] Spend and drift alerts are configured
- [ ] Limit rollback and emergency caps are verified

## 23. Troubleshooting guide

- **Spend spike:** segment by tenant, model, route, cache hit, and tool-step count; inspect routing and retry changes before raising limits.
- **Requests rejected too early:** compare estimates with provider usage and reservation expiry; adjust conservative margins using measured data.
- **Budget exceeded after timeout:** treat the call as possibly charged, reconcile later, and prevent automatic full-size retry.
- **Quality drop after enforcement:** inspect truncation and fallback model slices; add a bounded concise response rather than removing all limits.

## 24. Further reading and authoritative references

- [AI engineering reference](../references/ai-engineering.md)
- [OpenTelemetry metrics](https://opentelemetry.io/docs/specs/otel/metrics/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

**Related topics in this library:** `#1 Rate Limiting`, `#11 Timeouts`, `#12 Retries`, `#44 Backpressure`, `#61 Metrics`, `#88 Cost Optimization`, `#90 Serverless Limits`, `#116 LLM Evaluation & Eval Gates`, `#120 Model Routing & Fallbacks`.
