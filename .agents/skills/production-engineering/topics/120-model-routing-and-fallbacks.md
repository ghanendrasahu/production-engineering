---
topic: 120
title: Model Routing & Fallbacks
category: K
skill: production-engineering
status: stable
---

# 120 — Model Routing & Fallbacks

## 1. Topic name and metadata

- **Number:** 120 of 121
- **Title:** Model Routing & Fallbacks
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/120-model-routing-and-fallbacks.md`

## 2. What it is

Model routing selects an approved model or provider for a request; a fallback provides a defined alternative when the preferred path is unavailable, too slow, too costly, or unsuitable for the task.

## 3. Why it exists

Different models vary in quality, latency, context, price, region, and availability. A single provider or model can create an avoidable availability and cost bottleneck.

## 4. The engineering problem it solves

Routing must improve service outcomes without creating silent quality drift, data residency violations, retry storms, or incompatible output contracts. A fallback is useful only if its behavior and limits are known.

## 5. How it works internally

A classifier or policy evaluates task type, tenant policy, data sensitivity, context size, budget, and current provider health. It selects a model from an allowlist. The call has a deadline and receives a typed response. On eligible transient failure, the router may try one compatible alternative within the same request budget.

## 6. Architecture and design principles

Keep routing policy separate from model prompts and version both. Prefer explicit task classes and measured thresholds over opaque “smart routing.” Preserve output schema and safety policy across providers. Do not route sensitive data to a provider that is not approved for it.

## 7. When to use it

Use routing for multi-model products, regional availability, cost tiers, latency-sensitive tasks, provider redundancy, and staged model migration.

## 8. When NOT to use it

Do not add a router for one stable model with no distinct workload or availability requirement. Do not fallback across models when a failure may be caused by invalid input, authorization, or a non-idempotent side effect.

**Alternatives:** one managed provider with capacity reservations, a queue, response caching, or a deterministic local path.

## 9. Implementation strategies

Define an allowlist with capabilities, price, context, region, and quality evidence. Classify the request before sending it, propagate one deadline and budget, and retry only transient failures. Keep the fallback count bounded and return the selected model in internal telemetry.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Route:
    name: str
    max_input: int
    supports_tools: bool

ROUTES = (Route("primary", 10000, True), Route("fallback", 6000, False))
```

## 10. Production-grade implementation

**Scenario:** a customer assistant uses a high-quality primary model and a lower-cost fallback during provider saturation. Both must meet the same privacy and output policy.

Use health signals based on recent timeout and error rates, but avoid routing on one noisy failure. Check request compatibility before fallback: context length, tool support, region, safety policy, and budget. Send at most one fallback request, with a reduced context or concise mode only when the user-visible behavior is documented. For side-effecting agent steps, prefer durable recovery and human review rather than duplicate generation.

Shadow a candidate route, canary by tenant, compare quality and cost slices, and keep the previous policy alias for rollback.

## 11. Code examples (inline in section 9)

The route table is configuration data, not a complete health-aware router. Production selection should validate model capability and policy before use and should never let model output choose the route.

## 12. FastAPI integration where relevant

The API should expose stable behavior regardless of provider. Validate inputs once, create a request deadline and budget, and map exhausted or unavailable routes to an explicit degraded response rather than leaking provider-specific errors.

## 13. Distributed-system considerations

Health state and quotas are shared across workers. Use centralized or carefully partitioned state, add jitter to probe and retry traffic, and prevent every worker from switching simultaneously during a provider incident. Include route policy and model version in queued jobs.

## 14. AI/ML/LLM application examples where relevant

Route short classification to a small model, complex synthesis to a stronger model, and sensitive requests only to approved regions. A RAG route must use an embedding and generation combination known to be compatible with the index and eval gates.

## 15. Security considerations

Provider selection is a data-governance decision. Enforce residency, retention, encryption, and approved-model policy server-side. Never use a fallback that bypasses output validation, tool authorization, or tenant isolation.

## 16. Performance considerations

Routing logic should be cheaper than the saved work. Set connect and read deadlines, measure queue time separately, and avoid sequential fallback calls after a deadline has expired. Warm clients and connection pools per provider without creating unbounded idle resources.

## 17. Common mistakes

Retrying all errors; selecting a fallback with a shorter context than the request; hiding model changes from evaluation; using one global health flag; ignoring provider rate limits; and counting a fallback success as equivalent without measuring quality.

## 18. Anti-patterns

A retry storm that fans one request to every provider increases outage impact. A fallback that silently returns lower-quality or unsupported output violates the API contract. Routing based on user-supplied model names bypasses governance.

## 19. Monitoring and observability

Track route selection, fallback rate and reason, provider latency and errors, budget use, quality slices, context truncation, region, and data-policy denials. Alert on fallback saturation, route oscillation, and quality regression. Keep provider request IDs in restricted traces.

## 20. Testing strategies

Test provider timeout, rate limit, malformed response, capability mismatch, expired deadline, budget exhaustion, health-state races, and all non-retryable errors. Run shadow and canary evaluations across representative tasks. Assert that fallback never bypasses authorization or schema validation.

## 21. Deployment considerations

Version route tables and provider adapters, start in shadow mode, and canary progressively. Keep a static safe route and a kill switch for a failing provider. Roll back by restoring the previous route policy or disabling the affected provider, not by changing application code during the incident.

## 22. Production-readiness checklist

- [ ] Models and providers are allowlisted
- [ ] Capability, region, and data-policy checks run before routing
- [ ] One request deadline and budget span all attempts
- [ ] Retryable and non-retryable failures are classified
- [ ] Fallback count is bounded
- [ ] Output schema and guardrails are consistent
- [ ] Provider health and quota signals are observable
- [ ] Route changes pass quality and cost evals
- [ ] Data residency and retention are enforced
- [ ] Route rollback and provider kill switch are tested

## 23. Troubleshooting guide

- **Fallback rate increased:** segment by provider, route reason, region, and error class; inspect quotas and recent policy changes.
- **Quality fell after routing:** compare task slices and context truncation; revert the route policy or add an eval gate for the affected class.
- **Requests are duplicated:** inspect timeout handling and side effects; make generation and execution boundaries explicit.
- **Providers oscillate:** add hysteresis, longer health windows, and a stable canary route instead of reacting to every failure.

## 24. Further reading and authoritative references

- [AI engineering reference](../references/ai-engineering.md)
- [OpenTelemetry semantic conventions](https://opentelemetry.io/docs/specs/semconv/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

**Related topics in this library:** `#10 Circuit Breakers`, `#11 Timeouts`, `#12 Retries`, `#13 Exponential Backoff`, `#51 Feature Flags`, `#53 Canary Releases`, `#63 SLOs`, `#88 Cost Optimization`, `#117 LLM Cost & Token Budgets`, `#121 LLM Streaming & Cancellation`.
