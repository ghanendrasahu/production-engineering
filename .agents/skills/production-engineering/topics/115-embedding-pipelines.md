---
topic: 115
title: Embedding Pipelines
category: K
skill: production-engineering
status: stable
---

# 115 — Embedding Pipelines

## 1. Topic name and metadata

- **Number:** 115 of 121
- **Title:** Embedding Pipelines
- **Category:** K — AI & LLM Systems Engineering
- **Skill:** `production-engineering` ([SKILL.md](../SKILL.md))
- **Deep reference:** [ai-engineering.md](../references/ai-engineering.md)
- **Topic file:** `.agents/skills/production-engineering/topics/115-embedding-pipelines.md`

## 2. What it is

An embedding pipeline converts source records into stable vector representations and publishes them to a search or recommendation index with provenance, versioning, and retry behavior.

## 3. Why it exists

Documents change, models change, and indexes fail. A repeatable pipeline makes vector generation resumable, observable, and reversible instead of a one-off script that silently leaves stale records.

## 4. The engineering problem it solves

The system must process large inputs without duplicate writes, preserve source-to-vector lineage, handle provider limits, and migrate models without mixing incompatible dimensions or semantics. It also must honor updates and deletions.

## 5. How it works internally

A source event identifies a record version. Extraction and normalization produce bounded text, chunking creates deterministic units, an embedding worker calls a provider with a deadline, and an index writer upserts vectors. A checkpoint or outbox records completion. Failures are classified as transient, permanent, or policy-related and routed accordingly.

## 6. Architecture and design principles

Use content hashes and source versions for idempotency. Keep raw source, normalized text, embedding model, dimension, and index version explicit. Separate CPU extraction, provider calls, and index writes so each can scale and be backpressured. Prefer immutable output versions and an alias switch for migrations.

## 7. When to use it

Use a pipeline for document search, recommendations, clustering, semantic deduplication, and any workload where vectors must be kept aligned with changing source data.

## 8. When NOT to use it

Do not build an asynchronous pipeline for a tiny static corpus that can be embedded during deployment. Do not use embeddings when exact structured filtering is the actual requirement.

**Alternatives:** a synchronous batch job, lexical indexing, SQL predicates, or deterministic feature generation.

## 9. Implementation strategies

Emit one work item per source version and chunk. Use a deterministic key such as `source_id:version:chunk_id:model_version`; acknowledge the work item only after the index write succeeds. Apply provider concurrency limits, exponential backoff with jitter, and a dead-letter queue for permanent failures.

```python
import hashlib

def chunk_key(source_id: str, version: str, chunk_id: int, model: str) -> str:
    raw = f"{source_id}:{version}:{chunk_id}:{model}".encode()
    return hashlib.sha256(raw).hexdigest()
```

## 10. Production-grade implementation

**Scenario:** a daily import processes 500,000 documents and must migrate to a new embedding model while keeping search available.

Create a manifest for each run with source snapshot, code version, model, dimension, and target index. Read changes from an outbox or change feed, checkpoint after each successful upsert, and retain failed records with reason and attempt count. Rate-limit provider calls and expose remaining quota. Write the new model to a parallel index, run quality and freshness checks, then switch the read alias.

If a provider is unavailable, pause or reduce concurrency instead of creating an unbounded queue. If one record is malformed, isolate it and continue the batch while preserving an operator-visible failure count.

## 11. Code examples (inline in section 9)

The key helper gives replayed events the same destination. It is not a substitute for a unique constraint or conditional upsert in the index; both layers should enforce idempotency.

## 12. FastAPI integration where relevant

Expose ingestion status rather than embedding work directly in a request handler. Accept a source version or server-generated job ID, validate payload size, enqueue bounded work, and return `202 Accepted` with a status resource.

```python
from fastapi import FastAPI, status
from pydantic import BaseModel, Field

app = FastAPI()

class ReindexRequest(BaseModel):
    source_id: str = Field(min_length=1, max_length=200)
    version: str = Field(min_length=1, max_length=100)

@app.post("/embedding-jobs", status_code=status.HTTP_202_ACCEPTED)
async def enqueue_embedding(body: ReindexRequest):
    job_id = await enqueue_once(body.source_id, body.version)
    return {"job_id": job_id, "status": "queued"}
```

## 13. Distributed-system considerations

At-least-once delivery is normal, so writes must be idempotent. Provider quotas are shared across workers and need a centralized limiter or conservative partitioning. A stale completion must not overwrite a newer source version; use conditional writes comparing version numbers.

## 14. AI/ML/LLM application examples where relevant

For a RAG corpus, preserve document title, section, effective date, ACL, and source URL in each chunk. Re-embed only changed content when the model is unchanged, but rebuild all compatible records when changing the model unless a tested projection strategy exists.

## 15. Security considerations

Do not send confidential content to an embedding provider without an approved data-processing path. Encrypt queues and indexes, enforce tenant metadata, redact secrets before embedding, and restrict replay and backfill commands. Embedding logs should contain IDs and hashes, not source text.

## 16. Performance considerations

Batch provider requests within provider limits, reuse connections, and use bounded worker pools. Measure extraction, chunking, provider, queue, and index-write time separately. A larger batch can lower cost but increase retry waste and tail latency when one item fails.

## 17. Common mistakes

Missing source versions; acknowledging before index persistence; retrying permanent validation errors; allowing stale events to overwrite new vectors; embedding giant documents; ignoring provider rate limits; and deleting old vectors before the new index is proven.

## 18. Anti-patterns

A shell script that scans a directory and overwrites an index without a manifest cannot explain what was processed. An unbounded retry loop converts provider downtime into cost and queue exhaustion. Mixed model versions in one collection make quality regressions difficult to diagnose.

## 19. Monitoring and observability

Track source lag, queue depth, throughput, success and permanent-failure rates, retries, provider latency, quota responses, token or character volume, index freshness, orphan vectors, and stale-write rejections. Include run ID, source version, model version, and index version in traces.

## 20. Testing strategies

Test replay, out-of-order events, duplicate delivery, provider timeout, quota response, malformed content, deletion, partial batch failure, checkpoint resume, and model migration. Run a restore from a manifest into a disposable index and compare counts and quality metrics with the source snapshot.

## 21. Deployment considerations

Version pipeline code, schemas, model configuration, and index targets. Deploy workers with a feature flag for the new model, canary on a small corpus, and keep old workers able to finish in-flight work. Rollback stops new writes and moves the read alias back; it does not erase evidence needed for reconciliation.

## 22. Production-readiness checklist

- [ ] Work keys include source and model versions
- [ ] Upserts are idempotent and stale writes are rejected
- [ ] Provider calls have timeout, retry, and quota controls
- [ ] Queue, worker, and index resources are bounded
- [ ] Manifests and checkpoints support resume
- [ ] Permanent failures have an operator-visible DLQ
- [ ] Deletion and retention are implemented
- [ ] Data-processing approval covers the embedding provider
- [ ] New model output has a shadow quality comparison
- [ ] Alias rollback and reconciliation are rehearsed

## 23. Troubleshooting guide

- **Duplicate vectors:** inspect work-key construction and index upsert semantics; replay the manifest after fixing the unique key.
- **Stale search results:** compare source version, event order, index version, and alias; investigate stale-write rejection counts.
- **Queue growth:** inspect provider latency, quota responses, worker concurrency, and downstream index health; reduce intake before adding workers.
- **Quality regression:** compare model, chunker, normalization, corpus snapshot, and labeled retrieval results; do not infer cause from latency alone.

## 24. Further reading and authoritative references

- [AI engineering reference](../references/ai-engineering.md)
- [Apache Beam programming guide](https://beam.apache.org/documentation/programming-guide/)
- [pgvector documentation](https://github.com/pgvector/pgvector)

**Related topics in this library:** `#14 Idempotency`, `#15 Message Queues`, `#20 Dead Letter Queues`, `#44 Backpressure`, `#50 Cache Invalidation`, `#81 Database Migrations`, `#114 Vector Databases`, `#117 LLM Cost & Token Budgets`.
