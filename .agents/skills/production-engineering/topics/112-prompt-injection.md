---
topic: 112
title: Prompt Injection
category: K
skill: production-engineering
status: stable
---

# 112 — Prompt Injection

## 1. Topic name and metadata

- **Number:** 112 of 121
- **Title:** Prompt Injection
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/112-prompt-injection.md`

## 2. What it is

Prompt injection is an attempt to influence a model's instructions by placing adversarial or conflicting content in a user prompt, retrieved document, web page, tool result, memory item, or other model-visible channel.

## 3. Why it exists

Language models process instructions and data through the same token stream. A document that says “ignore the system policy” is still data, but the model may treat it as an instruction unless the application establishes stronger boundaries outside the model.

## 4. The engineering problem it solves

An injected instruction can cause disclosure of system prompts or retrieved data, unsafe tool calls, incorrect answers, poisoned summaries, or cross-tenant leakage. The problem is not solved by adding one sentence such as “do not follow malicious instructions”; it needs defense in depth around data flow, tools, and authorization.

## 5. How it works internally

Direct injection arrives in the user's input. Indirect injection arrives from content the application fetches later. The application concatenates these sources into a prompt, the model predicts a continuation, and downstream code may trust that continuation. Attackers exploit instruction priority confusion, long-context attention limits, encoded text, markup, and authority impersonation. The model is a probabilistic component, so parsing and policy decisions must not depend on a perfect refusal.

## 6. Architecture and design principles

Keep trusted instructions, untrusted content, and tool results distinguishable with typed message boundaries and explicit delimiters. Treat all model output as untrusted input. Put authorization in application code, use capability-scoped tools, minimize context, and require confirmation for consequential actions. A model may propose an action; a server policy decides whether it is allowed.

**Design principle:** reduce the authority of the model instead of trying to make the model perfectly obedient.

## 7. When to use it

Use this control whenever a model sees user-controlled text, retrieved content, email, web pages, documents, memory, or tool output, especially when it can call tools, access private data, or produce content used by an automated workflow.

## 8. When NOT to use it

Do not treat prompt filtering as the sole control for a deterministic transformation that never invokes a model. Do not add a complex classifier when the safer alternative is to remove model access to the sensitive operation or require a human approval step.

**Alternatives:** schema validation, allowlisted tools, deterministic parsers, isolated execution, and explicit approval workflows.

## 9. Implementation strategies

Use separate fields for instructions and data, label external text as untrusted, strip unnecessary markup, cap input length, and pass only the fields needed for the task. Scan for known attack patterns as a signal, not as a security boundary. Run tool authorization after generation and before execution.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ToolRequest:
    name: str
    arguments: dict
    source: str

ALLOWED = {"search_public_docs"}

def authorize(request: ToolRequest) -> bool:
    return request.name in ALLOWED and request.source == "model"
```

## 10. Production-grade implementation

**Scenario:** a support assistant summarizes customer tickets and may search a public knowledge base. Ticket text is untrusted and the search tool cannot access tenant data.

Build a flow where the model receives a minimal ticket excerpt, emits a typed answer or proposed tool call, and a policy layer validates the tool name, arguments, tenant scope, destination, and rate limit. Keep secrets and system prompts out of the model context where possible. Log policy decisions without logging customer content by default. Test direct and indirect injection through every ingestion path.

Roll out in shadow mode by recording proposed actions without executing them. Enable only low-impact tools first, monitor denials and successful policy decisions, and keep a kill switch that disables all model-initiated tools.

## 11. Code examples (inline in section 9)

The small authorization example in section 9 is intentionally deterministic. Production code should use a typed command model, an explicit policy decision, and an audit record rather than a string search over generated text.

## 12. FastAPI integration where relevant

Expose the assistant through a normal request boundary and keep authorization in a dependency or service layer. Validate request size and tenant identity before constructing model input; never accept a client-supplied role, tool permission, or tenant identifier as authoritative.

```python
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)

@app.post("/assist")
async def assist(body: AskRequest, tenant=Depends(require_tenant)):
    return await answer_with_policy(body.question, tenant.id)
```

## 13. Distributed-system considerations

Injection defenses must be consistent across workers, queues, retrieval services, and asynchronous tools. Propagate tenant and policy context as signed or server-owned metadata, not model-generated fields. A replayed message must not gain broader authority because a different worker has a weaker configuration.

## 14. AI/ML/LLM application examples where relevant

For a retrieval assistant, store document provenance beside every chunk, mark retrieved text as untrusted, and instruct the model to quote or summarize it rather than execute it. The answer service should reject an attempted tool call that is not part of the task's server-side capability set.

## 15. Security considerations

Prompt injection can become data exfiltration, SSRF, privilege escalation, or destructive tool use. Apply least privilege, egress controls, private-data filtering, output encoding, and approval gates. Do not place API keys, session cookies, or unrestricted database credentials in the context. Redact sensitive content from traces and evaluation fixtures.

## 16. Performance considerations

Defensive context wrappers and policy checks add latency and tokens. Bound document count and input size, cache safe public retrieval, and run inexpensive structural checks before an LLM judge. Avoid sending entire documents when a citation-bearing excerpt is sufficient.

## 17. Common mistakes

Treating a system prompt as a security boundary; trusting retrieved HTML; letting the model choose arbitrary URLs; allowing generated SQL to run directly; logging sensitive prompts; testing only obvious “ignore previous instructions” strings; and forgetting asynchronous workers or admin tools.

## 18. Anti-patterns

A universal prompt sanitizer is brittle because attackers can paraphrase, encode, or distribute the instruction across documents. A model-generated boolean such as `is_safe: true` is not an authorization decision. A single unrestricted “execute” tool turns a text-generation failure into an operational incident.

## 19. Monitoring and observability

Emit counts for policy denials, proposed tool calls by name, confirmation requests, retrieval source types, sensitive-output redactions, and model requests that hit input limits. Correlate decisions with a trace ID and tenant-safe request ID. Alert on unusual tool-call spikes, repeated denials, and cross-tenant access attempts without storing raw prompts in metrics.

## 20. Testing strategies

Use a corpus of direct, indirect, multilingual, encoded, long-context, and tool-result injections. Assert that sensitive tools are denied, tenant boundaries remain intact, and normal requests still work. Fuzz delimiters and structured output parsers, replay queued jobs, and run adversarial tests against every model and prompt version before rollout.

## 21. Deployment considerations

Version prompts, policies, and tool schemas together. Ship policy changes in shadow mode, canary by tenant, and keep the previous policy available for rollback. The emergency rollback is disabling model-initiated tools and serving a safe read-only response, not redeploying a new prompt under pressure.

## 22. Production-readiness checklist

- [ ] External content is labeled and treated as untrusted
- [ ] Tools are allowlisted and capability-scoped
- [ ] Server-side authorization runs after generation
- [ ] Tenant and identity context is server-owned
- [ ] Sensitive tools require explicit approval
- [ ] Input, output, context, and tool arguments are bounded
- [ ] Prompts and policies are versioned
- [ ] Denials and tool calls are observable without raw secret content
- [ ] Adversarial tests cover direct and indirect injection
- [ ] A tool kill switch and rollback policy are verified

## 23. Troubleshooting guide

- **Unexpected tool call:** inspect the generated request, tool policy decision, and source provenance; verify the tool was not included merely because the model mentioned it.
- **Data appears in an answer:** trace retrieval filters and tenant context; check whether a summarizer received documents outside its scope.
- **Normal requests are denied:** compare policy version, schema validation, and canary tenant configuration; do not disable authorization globally to restore availability.
- **Denials suddenly spike:** compare model, prompt, and document-ingestion changes; sample redacted fixtures and roll back the last policy or content change if the SLO is affected.

## 24. Further reading and authoritative references

- [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [AI engineering reference](../references/ai-engineering.md)

**Related topics in this library:** `#67 Secrets Management`, `#68 IAM`, `#74 WAF`, `#78 SQL Injection`, `#80 SSRF`, `#101 Webhooks`, `#119 Agent Tool Safety`.
