---
topic: 118
title: LLM Output Validation & Guardrails
category: K
skill: production-engineering
status: stable
---

# 118 — LLM Output Validation & Guardrails

## 1. Topic name and metadata

- **Number:** 118 of 121
- **Title:** LLM Output Validation & Guardrails
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/118-llm-output-validation-and-guardrails.md`

## 2. What it is

Output validation and guardrails constrain, parse, inspect, and safely handle model output before it reaches a user, tool, database, or workflow.

## 3. Why it exists

Model output is probabilistic text, even when a prompt requests JSON or a policy-compliant answer. Downstream systems require deterministic types, bounds, authorization, and safe rendering.

## 4. The engineering problem it solves

The application must reject malformed, unsafe, incomplete, or overconfident output without turning every uncertain result into an outage. Guardrails create a controlled boundary between generation and side effects.

## 5. How it works internally

The model emits a candidate. A parser validates syntax, a schema validates types and ranges, business rules validate semantics, and a policy layer decides whether the result can be shown or executed. Invalid output can be repaired with a bounded retry, sent to review, or replaced with a safe fallback.

## 6. Architecture and design principles

Use structured output features as an aid, not proof of correctness. Validate at the last responsible moment, keep schemas small, make failure explicit, and separate presentation safety from tool authorization. Guardrails should fail closed for side effects and fail gracefully for read-only answers.

## 7. When to use it

Use validation for JSON APIs, extraction, classification, routing, code generation, agent actions, moderation, and any model response consumed programmatically.

## 8. When NOT to use it

Do not build a second model-based judge for a simple type or range check. Do not promise that a content filter catches all harmful material; remove dangerous capability and require human review where the impact warrants it.

**Alternatives:** deterministic parsers, allowlists, typed APIs, templates, or a human approval queue.

## 9. Implementation strategies

Define a strict schema with required fields, enum values, maximum lengths, and numeric bounds. Reject unknown fields where appropriate and escape text at the final rendering sink. Use a limited repair attempt with the original failure reason, then stop.

```python
from pydantic import BaseModel, Field

class Draft(BaseModel):
    subject: str = Field(min_length=1, max_length=120)
    body: str = Field(min_length=1, max_length=5000)
    category: str = Field(pattern=r"^(billing|technical|other)$")
```

## 10. Production-grade implementation

**Scenario:** a model drafts support replies and can recommend a category, but cannot send a message directly.

Parse the response into the typed schema, run policy checks for personal data, promises, prohibited content, and tenant scope, then place the draft in an approval or delivery workflow. Preserve the raw candidate only in an access-controlled audit store. If parsing fails, request one bounded correction or return a safe “needs review” state. Never execute a tool from a free-form string.

Roll out validation in observe-only mode for existing traffic, measure rejection and false-positive rates, then enforce on high-impact routes first. A kill switch may disable automated actions, but it should not bypass validation.

## 11. Code examples (inline in section 9)

The schema illustrates deterministic validation. Business rules such as “a refund cannot exceed the invoice” belong in application code and data access, not in a prompt or a regex alone.

## 12. FastAPI integration where relevant

Declare response models for public endpoints and validate model output before returning it. Avoid returning arbitrary dictionaries from model calls because clients then inherit an unstable contract.

```python
from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.post("/draft", response_model=Draft)
async def draft_reply(request: UserRequest):
    candidate = await generate_draft(request.text)
    try:
        return Draft.model_validate(candidate)
    except ValueError as exc:
        raise HTTPException(502, "model returned an invalid draft") from exc
```

## 13. Distributed-system considerations

Validation must run in every consumer that can trigger a side effect, not only at the first API. Carry schema and policy versions with queued messages. Retries of invalid output should be bounded and idempotent; a poison response belongs in a review or dead-letter path.

## 14. AI/ML/LLM application examples where relevant

For an agent, validate tool name, argument schema, resource scope, and budget before execution. For RAG, require citations to known retrieved source IDs and reject citations that were not present in the context.

## 15. Security considerations

Use output encoding at HTML, SQL, shell, and URL sinks; schemas do not prevent injection into a later interpreter. Enforce authorization independently, redact secrets and personal data, and treat model-produced URLs and code as untrusted.

## 16. Performance considerations

Prefer local parsers and schema checks over another model call. Keep repair attempts bounded, stream only after framing and validation rules are defined, and measure validation latency separately. A slower safe fallback is better than an unbounded retry loop.

## 17. Common mistakes

Accepting “valid JSON” without semantic checks; trusting enum values from the model; using regex as a full parser; executing generated SQL or shell; returning partial output as success; and logging raw sensitive candidates.

## 18. Anti-patterns

A guardrail that merely asks the model whether its answer is safe is not independent validation. A repair loop with no attempt cap can multiply cost and latency. A schema with every field optional allows malformed success to pass unnoticed.

## 19. Monitoring and observability

Track parse failures, schema violations by field, policy denials, repair attempts, fallback responses, side-effect approvals, output length, and validation latency. Correlate with model, prompt, schema, and policy versions while redacting content. Alert on sudden changes in rejection or repair rates.

## 20. Testing strategies

Test malformed JSON, extra fields, wrong types, boundary lengths, Unicode, escaped content, conflicting fields, prompt injection, policy violations, and valid-but-business-invalid values. Fuzz parsers and verify dangerous sinks use output encoding. Replay incident samples after every schema or model change.

## 21. Deployment considerations

Version schemas and policies, run shadow validation before enforcement, and canary by endpoint. Keep a safe read-only fallback and the previous schema available during rollout. Rollback disables automated side effects or restores the prior model/policy alias, not the validation boundary.

## 22. Production-readiness checklist

- [ ] Model outputs are parsed into typed structures
- [ ] Required fields, ranges, lengths, and enums are enforced
- [ ] Business rules run outside the model
- [ ] Side-effect tools have independent authorization
- [ ] Output is encoded at each rendering or interpreter sink
- [ ] Repair attempts and retries are bounded
- [ ] Invalid results have an explicit fallback
- [ ] Schema and policy versions are observable
- [ ] Sensitive candidates are protected and redacted in logs
- [ ] Adversarial and boundary tests pass

## 23. Troubleshooting guide

- **Parse failures spike:** compare model, prompt, schema, and provider structured-output behavior; inspect redacted examples and revert the candidate change if needed.
- **Valid drafts are rejected:** separate syntax, schema, business, and policy failure counts; adjust only the rule with evidence.
- **Unsafe content passes:** inspect the final sink and policy path; add a deterministic block or approval requirement rather than relying on another prompt.
- **Latency rises:** measure repair count and validator time; cap retries and use a local parser.

## 24. Further reading and authoritative references

- [Pydantic validation documentation](https://docs.pydantic.dev/latest/concepts/models/)
- [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)
- [AI engineering reference](../references/ai-engineering.md)

**Related topics in this library:** `#67 Secrets Management`, `#68 IAM`, `#78 SQL Injection`, `#79 XSS`, `#80 SSRF`, `#101 Webhooks`, `#116 LLM Evaluation & Eval Gates`, `#119 Agent Tool Safety`.
