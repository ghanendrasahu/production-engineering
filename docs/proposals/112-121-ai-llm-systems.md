# Accepted proposal: AI and LLM systems engineering

Status: **accepted**

This proposal extends the frozen 1–111 catalog with topics 112–121. The original
scope remains unchanged: extensions are append-only and receive stable IDs.

## Why this scope is needed

The repository already includes an AI engineering deep reference and an agent
orchestration example, but the topic catalog has no AI-specific topics. That
makes retrieval less precise for production systems where the hard problems are
not generic HTTP or database concerns: untrusted prompts, retrieval freshness,
embedding migrations, evaluation gates, token budgets, model failure, and tool
authorization.

## Topics

| Number | Topic | Primary concern |
|---:|---|---|
| 112 | Prompt Injection | Treat model-visible content as untrusted input |
| 113 | Retrieval-Augmented Generation | Fresh, attributable, bounded retrieval |
| 114 | Vector Databases | Similarity search correctness and operations |
| 115 | Embedding Pipelines | Reproducible, idempotent vector generation |
| 116 | LLM Evaluation & Eval Gates | Detect regressions before release |
| 117 | LLM Cost & Token Budgets | Bound spend and preserve service quality |
| 118 | LLM Output Validation & Guardrails | Enforce structured, safe outputs |
| 119 | Agent Tool Safety | Least privilege and approval boundaries |
| 120 | Model Routing & Fallbacks | Availability, quality, and cost trade-offs |
| 121 | LLM Streaming & Cancellation | Responsive streaming without leaked work |

## Acceptance criteria

Each topic must use the existing 24-section document contract, link to an
appropriate deep reference, include implementation and failure-path guidance,
and pass the repository's link, placeholder, code-fence, metadata, and secret
checks. The registry and generated index are updated in the same change that
introduces the extension set. After acceptance, each topic document is landed
in its own commit to keep review and rollback granular.

## Boundaries

These topics cover production engineering, not model training theory or prompt
writing as a creative practice. Model provider behavior is treated as a
replaceable dependency. Recommendations must state their requirement,
trade-offs, failure mode, verification method, and rollout or rollback path.
