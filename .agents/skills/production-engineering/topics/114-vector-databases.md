---
topic: 114
title: Vector Databases
category: K
skill: production-engineering
status: stable
---

# 114 — Vector Databases

## 1. Topic name and metadata

- **Number:** 114 of 121
- **Title:** Vector Databases
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/114-vector-databases.md`

## 2. What it is

A vector database stores numeric embeddings with metadata and returns records whose vectors are nearest to a query vector under a chosen distance function.

## 3. Why it exists

Exact comparison against every vector becomes expensive as a corpus grows. Vector indexes provide approximate nearest-neighbor search and operational features such as filtering, replication, updates, and persistence.

## 4. The engineering problem it solves

Semantic search and recommendation need low-latency candidate retrieval over high-dimensional representations. The engineering challenge is balancing recall, latency, memory, updates, filtering, and operational correctness rather than selecting an index by benchmark alone.

## 5. How it works internally

Common indexes include inverted file structures that search selected clusters, graph indexes that traverse a neighborhood, and quantized representations that reduce memory. Cosine similarity, dot product, and Euclidean distance are not interchangeable. Search parameters trade work for recall, and metadata filtering may happen before, during, or after vector traversal with different correctness and performance consequences.

## 6. Architecture and design principles

Treat the embedding model, dimension, normalization, distance metric, and index parameters as one immutable schema. Store a stable record ID and source version beside every vector. Separate namespaces by tenant or enforce a proven metadata filter. Prefer a managed database or an existing relational extension when workload and operational requirements fit it.

## 7. When to use it

Use a vector database when semantic retrieval, recommendations, duplicate detection, or similarity lookup has enough data or latency demand to justify an index.

## 8. When NOT to use it

Do not use vector search for exact identifiers, financial totals, authorization decisions, or a small corpus that a relational or in-memory scan handles comfortably. Do not adopt a specialized service before measuring query volume, recall, and operational cost.

**Alternatives:** PostgreSQL with a vector extension, a search engine's vector field, an in-memory index, or lexical search.

## 9. Implementation strategies

Define a collection schema with dimension, metric, tenant key, source ID, and embedding version. Upsert by a deterministic document-version-chunk ID, query with a bounded `top_k`, and apply a server-side tenant filter. Keep index build and compaction work away from request-critical resources.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class VectorRecord:
    record_id: str
    vector: list[float]
    tenant_id: str
    embedding_version: str

def validate_vector(record: VectorRecord, dimension: int) -> None:
    if len(record.vector) != dimension:
        raise ValueError("embedding dimension does not match index schema")
```

## 10. Production-grade implementation

**Scenario:** a knowledge service has 20 million chunks, three embedding versions during migration, and strict tenant isolation.

Create one collection or partition per compatible schema, not a mixed-dimension table. Use deterministic IDs and an outbox so source updates cannot create duplicate vectors. Measure recall against a labeled query set at the chosen latency target. Configure replicas, backups, compaction, quotas, and a capacity alarm. Make filter behavior explicit: test that a tenant with no matching records never receives another tenant's candidate.

Build the next index in parallel, dual-write new content, backfill with checkpoints, compare shadow results, and switch a read alias only after consistency and quality gates pass. Retain the old index for rollback and deletion reconciliation.

## 11. Code examples (inline in section 9)

The validation helper belongs at the write boundary. It prevents an apparently successful write into a collection whose vectors cannot be compared correctly; the database should enforce the same contract where its API permits.

## 12. FastAPI integration where relevant

Keep vector-client construction outside request handlers and bound query parameters in the request model. Derive tenant filters from authentication, not from the JSON body. Return source IDs and scores as typed fields while avoiding a claim that the score is a probability.

```python
from pydantic import BaseModel, Field

class SimilarityQuery(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    limit: int = Field(default=8, ge=1, le=50)
```

## 13. Distributed-system considerations

Replication can make newly written vectors invisible to reads temporarily. Define read-after-write behavior, retry only safe reads, and expose index version in responses. A queue-based backfill needs idempotency, checkpoints, bounded concurrency, and a dead-letter path for malformed records.

## 14. AI/ML/LLM application examples where relevant

In RAG, vector retrieval should be combined with source metadata and often lexical search. Use a reranker when semantic candidates are broad, but keep the vector database responsible for candidate generation, not for deciding whether a generated answer is true.

## 15. Security considerations

Enforce tenant and document ACL filters in the query service or database. Protect embeddings and metadata because embeddings can encode sensitive content and source IDs can reveal document existence. Encrypt data, restrict administrative index operations, and scrub vectors from ordinary application logs.

## 16. Performance considerations

Tune memory, graph construction, search breadth, quantization, and replica count against a workload-specific recall and latency curve. Avoid unbounded `top_k`, repeated query embedding, and loading the whole index into each web worker. Monitor CPU, memory, disk, compaction, cache hit rate, and p95/p99 search latency.

## 17. Common mistakes

Mixing distance metrics; changing dimensions in place; using random IDs that make replay non-idempotent; applying ACL filters after retrieval; ignoring deleted records; benchmarking with synthetic queries only; and treating approximate results as deterministic without defining acceptable recall.

## 18. Anti-patterns

A global collection plus a client-side tenant filter creates a catastrophic leak if one caller omits the predicate. Rebuilding the only production index in place removes rollback. Storing vectors without their model version makes future similarity comparisons uninterpretable.

## 19. Monitoring and observability

Track query count, empty-result rate, filter rejection, search latency, recall on a canary query set, index freshness, vector-write failures, backlog, disk usage, memory pressure, replica lag, and index version. Trace query hash and collection version, not raw vectors or sensitive text.

## 20. Testing strategies

Test dimension and metric validation, deterministic upsert, replay, deletion, tenant filtering, replica lag, backup restore, index rebuild, malformed metadata, and resource limits. Run a labeled recall suite and a load test at expected concurrency. Assert that changing embedding versions routes writes and reads to compatible collections.

## 21. Deployment considerations

Treat collection schema and index parameters as versioned infrastructure. Provision capacity before backfill, throttle migration traffic, and canary reads. Roll back by restoring the previous read alias or collection, then reconcile writes made during the canary window.

## 22. Production-readiness checklist

- [ ] Dimension, normalization, and distance metric are documented
- [ ] Embedding version is stored with every record
- [ ] IDs make upsert and replay idempotent
- [ ] Tenant and ACL filtering is server-side
- [ ] Backups and restore tests are complete
- [ ] Recall and p99 targets are measured on representative queries
- [ ] Index build, compaction, and backfill are bounded
- [ ] Collection versions support rollback
- [ ] Sensitive vectors and metadata are access-controlled
- [ ] Capacity and index freshness alerts exist

## 23. Troubleshooting guide

- **Recall fell:** compare embedding version, normalization, metric, filter selectivity, and search breadth; use the labeled suite rather than inspecting one result.
- **Latency rose:** inspect memory pressure, compaction, replica saturation, and `top_k`; revert a parameter change if the p99 SLO is affected.
- **New documents missing:** check write queue, collection alias, embedding failures, and replica lag.
- **Wrong tenant result:** stop the endpoint, audit query construction and cache keys, and verify the database-side filter with a negative isolation test.

## 24. Further reading and authoritative references

- [FAISS documentation](https://faiss.ai/)
- [pgvector documentation](https://github.com/pgvector/pgvector)
- [AI engineering reference](../references/ai-engineering.md)

**Related topics in this library:** `#25 Database Indexing`, `#26 Query Optimization`, `#29 Read Replicas`, `#32 Replication`, `#50 Cache Invalidation`, `#67 Secrets Management`, `#113 Retrieval-Augmented Generation`, `#115 Embedding Pipelines`.
