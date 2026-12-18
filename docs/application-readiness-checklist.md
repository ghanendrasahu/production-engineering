# AI Application Readiness Checklist

Use this checklist before shipping an application that was built with, depends on,
or exposes AI/ML/LLM behavior. It is intentionally **AI-first**: complete the
universal baseline, select the closest AI application profile, then add the
runtime profile that matches the product (web/API, worker, mobile, and so on).

This is an evidence checklist, not a compliance score. A checked box means the
team can point to a test, dashboard, configuration, decision, or owner. Marking
an item `N/A` requires a written reason. A model response, prompt, or vendor
claim is not evidence of authorization, correctness, or safety.

## How to use it

1. Write the app name, owner, users, data classes, model/provider, and intended
   impact.
2. Complete the universal baseline for every app.
3. Select one or more AI profiles:
   - **Chat / Copilot** — conversational assistants and content generation.
   - **RAG / Knowledge** — retrieval, citations, enterprise search, and memory.
   - **Agent / Tool-using** — systems that call APIs, write files, or take actions.
   - **AI API / Feature** — a model-backed endpoint embedded in another product.
   - **Batch / ML Pipeline** — ingestion, embedding, training, scoring, or jobs.
4. Complete a runtime overlay: Web/API, Frontend, Mobile, Worker, Event-Driven,
   Serverless, or Infrastructure/Platform.
5. Attach evidence and record open risks. Apply the verdict rules at the end.

## Review record

- **Application:** ______________________________
- **Version / commit:** _________________________
- **Owner:** ___________________________________
- **Reviewer:** ________________________________
- **Data classes:** public / internal / confidential / regulated
- **Model/provider and region:** _________________
- **Impact:** low / medium / high / safety-critical
- **Target SLO or user promise:** _________________
- **Review date:** ______________________________

## Severity

- **CRITICAL:** security, privacy, authorization, correctness, or availability
  failure. Open CRITICAL items block shipment.
- **HIGH:** required for safe operation. Ship only with an explicit compensating
  control and accepted owner.
- **MEDIUM:** required when the stated scale, impact, or data class applies.
- **LOW:** useful improvement; do not let it hide a missing critical control.

## 1. Universal baseline — every application

### Product and architecture

- [ ] **HIGH** Owner, users, supported environments, and production purpose are documented. Evidence: service catalog or design doc.
- [ ] **HIGH** Success metrics, SLOs or acceptance criteria, and capacity assumptions are measurable. Evidence: SLO or acceptance document.
- [ ] **HIGH** The design is the simplest option that satisfies the requirements. Evidence: architecture decision record.
- [ ] **CRITICAL** Trust boundaries, data flows, dependencies, and failure domains are documented. Evidence: data-flow or threat-model diagram.

### Correctness and data

- [ ] **CRITICAL** Inputs are validated at the boundary and domain invariants are enforced in code or storage. Evidence: schemas, constraints, negative tests.
- [ ] **HIGH** Duplicate, concurrent, replayed, and out-of-order operations have defined behavior. Evidence: idempotency or concurrency tests.
- [ ] **HIGH** Data classification, retention, deletion, backup, and recovery responsibilities are defined. Evidence: data inventory and restore/deletion test.
- [ ] **HIGH** Database and index changes are compatible with the deployment order. Evidence: migration rehearsal or rollback plan.

### Failure and resources

- [ ] **CRITICAL** Every external dependency has connect/read deadlines and a defined degraded behavior. Evidence: timeout configuration and dependency-down test.
- [ ] **HIGH** Retries are bounded, jittered, limited to transient failures, and safe for the operation. Evidence: retry policy and idempotency proof.
- [ ] **HIGH** Queues, pools, payloads, concurrency, storage, and retries are bounded. Evidence: configured limits and saturation test.
- [ ] **CRITICAL** Deployment, rollback, feature-disable, and configuration-recovery paths are tested. Evidence: rollback or kill-switch drill.

### Security and operations

- [ ] **CRITICAL** Authentication and authorization are enforced at every sensitive entry point. Evidence: authorization matrix and bypass tests.
- [ ] **CRITICAL** Secrets come from an approved manager; logs, traces, errors, and artifacts redact sensitive data. Evidence: secret scan and redaction test.
- [ ] **HIGH** Dependencies, containers, build provenance, and applicable OWASP risks are reviewed. Evidence: security scan report.
- [ ] **HIGH** Logs are structured and correlated with a request, job, or trace identifier. Evidence: sample logs and correlation test.
- [ ] **HIGH** Metrics, dashboards, alerts, and runbooks cover traffic, errors, latency, and saturation. Evidence: dashboard and runbook links.
- [ ] **HIGH** An owner and on-call path exist; open risks have owners, due dates, and explicit acceptance. Evidence: service record and risk register.

## 2. AI profile — Chat / Copilot

- [ ] **CRITICAL** User, tenant, and conversation authorization is enforced outside the model. Evidence: cross-tenant and unauthorized-session tests.
- [ ] **CRITICAL** Prompt injection and malicious user content are treated as untrusted input. Evidence: adversarial test corpus and policy decisions.
- [ ] **HIGH** System instructions, user content, memory, and tool results have explicit trust boundaries. Evidence: message construction design.
- [ ] **HIGH** Output is validated, length-bounded, encoded at the final sink, and safe when incomplete. Evidence: schema and rendering tests.
- [ ] **HIGH** Context, output tokens, model calls, wall time, and spend have per-request and per-tenant budgets. Evidence: budget dashboard and limit tests.
- [ ] **HIGH** Streaming disconnect, cancellation, provider timeout, and partial-response behavior are defined. Evidence: cancellation integration tests.
- [ ] **HIGH** Conversation retention, deletion, export, and sensitive-memory behavior are documented. Evidence: data lifecycle test.
- [ ] **MEDIUM** Quality, refusal, citation, latency, and cost are evaluated by meaningful user slices. Evidence: versioned eval report.

## 3. AI profile — RAG / Knowledge

- [ ] **CRITICAL** Retrieval applies tenant, ACL, document status, and retention filters before context reaches the model. Evidence: negative isolation tests.
- [ ] **HIGH** Every chunk carries source ID, source version, provenance, ACL, and embedding/index version. Evidence: index schema inspection.
- [ ] **HIGH** Ingestion is idempotent, resumable, observable, and handles deletion as well as updates. Evidence: replay, checkpoint, and deletion tests.
- [ ] **HIGH** Chunking, retrieval, reranking, citation, and abstention behavior are evaluated on labeled queries. Evidence: recall and answer-support report.
- [ ] **HIGH** Index migrations support shadowing, consistency checks, alias switching, and rollback. Evidence: migration drill.
- [ ] **HIGH** Stale, empty, conflicting, or unavailable retrieval has an explicit user-visible response. Evidence: failure-path tests.
- [ ] **MEDIUM** Search latency, index lag, empty-result rate, citation coverage, and source freshness are monitored. Evidence: dashboard.

## 4. AI profile — Agent / Tool-using

- [ ] **CRITICAL** Tools are narrow, typed, allowlisted, and authorized server-side; generic shell or unrestricted HTTP is not exposed. Evidence: tool inventory and policy tests.
- [ ] **CRITICAL** Capabilities are scoped to task, user, tenant, resource, risk, time, and budget. Evidence: capability and expiry tests.
- [ ] **CRITICAL** High-impact, destructive, financial, external, or irreversible actions require an independent approval. Evidence: approval-bypass tests.
- [ ] **HIGH** Tool arguments and results are validated, bounded, provenance-tagged, and treated as untrusted content. Evidence: schema and injection tests.
- [ ] **HIGH** Writes are idempotent and rechecked against current state immediately before execution. Evidence: duplicate and stale-plan tests.
- [ ] **HIGH** Agent loops have maximum steps, time, tokens, concurrency, and spend. Evidence: budget exhaustion tests.
- [ ] **HIGH** Cancellation, stuck tools, worker shutdown, and partial workflow recovery are defined. Evidence: interruption drill.
- [ ] **HIGH** Every proposed, approved, denied, and executed action has a protected audit record. Evidence: audit query and redaction review.

## 5. AI profile — AI API / Feature

- [ ] **CRITICAL** The API contract does not let callers choose unauthorized models, tools, tenants, regions, or quotas. Evidence: boundary tests.
- [ ] **HIGH** Request and response schemas are versioned, strict, and backward-compatible. Evidence: contract tests.
- [ ] **HIGH** Rate limits cover requests, tokens, concurrency, and expensive operations. Evidence: 429 and quota tests.
- [ ] **HIGH** Provider errors, timeouts, rate limits, malformed output, and unavailable models map to stable application behavior. Evidence: provider fault tests.
- [ ] **HIGH** Model, prompt, policy, provider, and pricing configuration are versioned and observable. Evidence: request metadata and release manifest.
- [ ] **HIGH** Cost, quality, latency, refusal, safety, and abuse signals are attributed by tenant and route. Evidence: dashboards.

## 6. AI profile — Batch / ML Pipeline

- [ ] **CRITICAL** Dataset lineage, consent, retention, feature/label definitions, and access controls are documented. Evidence: data inventory and lineage.
- [ ] **HIGH** Jobs are idempotent, checkpointed, resumable, bounded, and safe under duplicate delivery. Evidence: replay and resume tests.
- [ ] **HIGH** Model, code, data, feature, embedding, and output versions are recorded for reproducibility. Evidence: run manifest.
- [ ] **HIGH** Provider quotas, concurrency, token/compute budget, backpressure, and dead-letter handling are configured. Evidence: capacity and failure tests.
- [ ] **HIGH** Data quality, drift, evaluation, regression, and promotion gates block unsafe releases. Evidence: eval report and pipeline gate.
- [ ] **MEDIUM** Partial results, late data, retries, and downstream publication semantics are documented. Evidence: recovery runbook.

## 7. Runtime overlays

Select every overlay that applies. The AI profile does not replace runtime engineering.

### Web / API

- [ ] **HIGH** TLS, security headers, CORS/CSRF policy, request-size limits, and rate limits are configured. Evidence: gateway config and integration tests.
- [ ] **HIGH** Health, readiness, graceful shutdown, and dependency behavior are correct. Evidence: probe tests and termination drill.
- [ ] **HIGH** API contract, pagination, versioning, error format, and compatibility policy are documented. Evidence: OpenAPI or contract tests.

### Frontend / Mobile / Desktop

- [ ] **CRITICAL** Authentication state, local storage, permissions, and sensitive data handling are secure. Evidence: platform security review.
- [ ] **HIGH** Accessibility, supported platforms, offline/slow-network, loading, partial, and failure states are tested. Evidence: device/browser matrix.
- [ ] **HIGH** Release, staged rollout, forced upgrade, updater, and rollback behavior are documented where applicable. Evidence: release drill.

### Worker / Event-Driven

- [ ] **CRITICAL** Events/jobs are authenticated, schema-versioned, replay-safe, and safe under at-least-once delivery. Evidence: signature, schema, and replay tests.
- [ ] **HIGH** Queue age, depth, concurrency, poison messages, DLQ, redrive, and shutdown behavior are observable. Evidence: queue dashboard and drill.
- [ ] **HIGH** Producer and consumer changes remain compatible during rolling deployment. Evidence: compatibility matrix.

### Serverless / Function

- [ ] **HIGH** Timeout, memory, concurrency, payload, ephemeral storage, and invocation limits are configured. Evidence: function config and burst test.
- [ ] **HIGH** Cold starts, duplicate invocation, partial failure, event age, and retry behavior are handled. Evidence: failure tests.
- [ ] **CRITICAL** IAM, environment secrets, logs, tracing, cost alarms, and deployment aliases are configured. Evidence: IAM review and dashboards.

## 8. Verdict rules

- Any open **CRITICAL** item → **DO NOT SHIP**.
- An open **HIGH** item requires a compensating control and named acceptance by
  the requester; otherwise → **DO NOT SHIP**.
- Missing evidence is not equivalent to a pass.
- If all critical/high items have evidence → **SHIP** or **SHIP WITH FIXES** with
  dated follow-up items.

## Related topics

- `#112 Prompt Injection`
- `#113 Retrieval-Augmented Generation`
- `#116 LLM Evaluation & Eval Gates`
- `#117 LLM Cost & Token Budgets`
- `#118 LLM Output Validation & Guardrails`
- `#119 Agent Tool Safety`
- `#120 Model Routing & Fallbacks`
- `#121 LLM Streaming & Cancellation`
- `#63 SLOs`, `#66 Observability`, `#87 Chaos Engineering`
