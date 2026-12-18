---
topic: 113
title: Retrieval-Augmented Generation
category: K
skill: production-engineering
status: stable
---

# 113 — Retrieval-Augmented Generation

## 1. Topic name and metadata

- **Number:** 113 of 121
- **Title:** Retrieval-Augmented Generation
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/113-retrieval-augmented-generation.md`

## 2. What it is

Retrieval-augmented generation (RAG) retrieves relevant, permitted context at request time and supplies it to a language model so the answer can use current or private source material.

## 3. Why it exists

Model parameters are stale, cannot contain every private document, and are difficult to update safely. Retrieval separates knowledge freshness and access control from model deployment.

## 4. The engineering problem it solves

A production assistant needs attributable answers over changing material while respecting tenant permissions, latency budgets, and deletion requests. RAG addresses availability of context; it does not guarantee truth, authorization, or good ranking.

## 5. How it works internally

An ingestion pipeline extracts text, preserves metadata, chunks content, creates embeddings, and writes records to a searchable index. A query is normalized and embedded, candidate chunks are retrieved, optional lexical and semantic results are fused, a reranker selects a bounded context, and the model generates an answer with citations. Retrieval and generation are separate failure domains.

## 6. Architecture and design principles

Keep source identity, version, tenant, ACL, and timestamps beside every chunk. Filter by authorization before or during retrieval, not after generation. Preserve enough overlap to retain meaning but avoid duplicated context. Make retrieval deterministic enough to debug, and return “not found” rather than filling gaps with plausible text.

## 7. When to use it

Use RAG for policy assistants, product documentation, support search, internal knowledge, and workflows requiring citations or rapid updates.

## 8. When NOT to use it

Do not add RAG when a relational query or deterministic API already provides the authoritative answer. It is a poor substitute for transactional state, and indiscriminate retrieval can reduce answer quality.

**Alternatives:** SQL queries, search-only interfaces, curated tool calls, or a smaller supervised model.

## 9. Implementation strategies

Start with hybrid retrieval: lexical search handles exact identifiers while vector search handles paraphrases. Apply tenant and document status filters, rerank a small candidate set, and include source IDs in the prompt. Store an ingestion version so embeddings can be rebuilt without losing the previous index.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Chunk:
    text: str
    source_id: str
    tenant_id: str
    version: str

def build_context(chunks: list[Chunk], tenant_id: str, limit: int = 8) -> str:
    permitted = [c for c in chunks if c.tenant_id == tenant_id]
    return "\n\n".join(f"[{c.source_id}] {c.text}" for c in permitted[:limit])
```

## 10. Production-grade implementation

**Scenario:** a multi-tenant support assistant indexes versioned runbooks and product manuals. Documents are ingested asynchronously, answers must cite sources, and deletion must take effect promptly.

Use an outbox or queue for ingestion, idempotency keys for each document version, and a searchable record that can be disabled before physical cleanup. Enforce ACL predicates in the retrieval query. Return source IDs and retrieval scores for diagnostics, but do not expose internal scores as a confidence guarantee. Set deadlines for embedding, search, reranking, and generation independently.

Roll out a new chunker or embedding model by dual-writing a shadow index, comparing recall and answer evals, then switching a tenant-scoped alias. Keep the old index until rollback and deletion parity are verified.

## 11. Code examples (inline in section 9)

The example demonstrates permission filtering before context assembly. A real implementation should make the filter part of the data-store query so an oversized candidate set cannot leak through application memory.

## 12. FastAPI integration where relevant

The endpoint should derive tenant identity from authenticated claims and pass a request deadline through the retrieval pipeline. Validate question length, return a stable response schema, and make citations structured rather than requiring clients to parse prose.

```python
from pydantic import BaseModel, Field

class Answer(BaseModel):
    text: str
    citations: list[str]

class Question(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
```

## 13. Distributed-system considerations

Ingestion, indexing, retrieval, and generation are independently scalable. Queue messages need document-version idempotency, bounded retries, and a dead-letter path. Replicated indexes may be eventually consistent; expose an ingestion status and define whether a newly published document is allowed to miss the read-after-write window.

## 14. AI/ML/LLM application examples where relevant

For a policy assistant, retrieve only current policies, include effective dates, and require the answer to cite the policy ID. If no permitted chunk meets the retrieval threshold, the assistant should state that it lacks evidence instead of guessing.

## 15. Security considerations

RAG is an access-control boundary. Filter by tenant and ACL, protect source metadata, sanitize retrieved markup, and treat documents as possible prompt injections. Honor retention and deletion workflows across object storage, queues, indexes, caches, and evaluation datasets.

## 16. Performance considerations

Embedding and reranking can dominate latency and cost. Cache only authorization-safe results, cap candidate and context counts, batch ingestion work, and measure retrieval latency separately from model latency. Keep chunk metadata compact and use approximate nearest-neighbor indexes only when measured scale requires them.

## 17. Common mistakes

Chunking by arbitrary character count; losing page or section provenance; retrieving before applying ACLs; indexing deleted documents; using only vector search for exact error codes; stuffing every result into the prompt; and treating similarity as factual confidence.

## 18. Anti-patterns

A single global index with application-side filtering is dangerous because a missed predicate becomes a tenant leak. A forever-growing index without document versions cannot implement reliable updates. A fallback that answers from model memory without labeling the missing evidence hides retrieval failure.

## 19. Monitoring and observability

Track ingestion success and age, index lag, retrieval latency, empty-result rate, candidate counts, citation coverage, answer refusal rate, and tenant-filter denials. Sample traces with query hash, index version, source IDs, and model version while redacting source text. Alert on stale ingestion and sudden empty-result or ACL-denial changes.

## 20. Testing strategies

Test extraction, chunk boundaries, metadata preservation, ACL isolation, deletion, idempotent replay, index rebuild, empty retrieval, stale replicas, and timeout behavior. Maintain labeled queries for recall and answer citation evaluation. Replay production-shaped queries against a shadow index before changing chunking or embeddings.

## 21. Deployment considerations

Use versioned indexes and aliases, dual-run retrieval during migrations, and canary by tenant or traffic percentage. Rollback means moving the read alias to the previous index and stopping new writes if needed. Verify deletion parity before retiring the old index.

## 22. Production-readiness checklist

- [ ] Every chunk has source, version, tenant, and ACL metadata
- [ ] Authorization is enforced in retrieval
- [ ] Ingestion is idempotent and observable
- [ ] Deletion propagates to all stores and caches
- [ ] Context and candidate counts are bounded
- [ ] Answers expose structured citations
- [ ] Empty or stale retrieval has an explicit behavior
- [ ] Index versions support shadowing and rollback
- [ ] Retrieval and answer quality have labeled eval sets
- [ ] Prompt-injection defenses cover document content

## 23. Troubleshooting guide

- **Wrong answer with relevant sources:** inspect chunk boundaries, reranking, and prompt placement; compare the answer against the cited text.
- **No results after publishing:** check queue age, index alias, embedding compatibility, and replica lag.
- **Cross-tenant result:** stop serving the affected index, audit the filter and cache key, and rotate access logs; do not merely hide the citation.
- **Latency regression:** split retrieval, reranking, and generation timings; reduce candidates or revert the index version based on the measured bottleneck.

## 24. Further reading and authoritative references

- [AI engineering reference](../references/ai-engineering.md)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [Information retrieval overview](https://nlp.stanford.edu/IR-book/)

**Related topics in this library:** `#2 Caching`, `#14 Idempotency`, `#20 Dead Letter Queues`, `#35 Eventual Consistency`, `#67 Secrets Management`, `#68 IAM`, `#114 Vector Databases`, `#115 Embedding Pipelines`.
