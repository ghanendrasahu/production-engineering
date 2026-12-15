# Source Review Backlog

Tracking issue: [#14 — Independent review of 111 topics against primary sources](https://github.com/ghanendrasahu/production-engineering/issues/14).
Issue #14 was **closed after batch 1** — it tracked the review *workflow*, which
is now demonstrated end-to-end. The remaining batches are tracked here, in this
file, not by that issue.

Status: **batch 1 (topics 1–8) reviewed and verified 2026-12-14; batches 2–13
pending.** This is a backlog, not a claim that review is complete.
Do not assign a reviewer name unless that person has agreed to the work.

## Completed batches

| Batch | Topics | Completed | Primary sources recorded |
|---|---|---|---|
| 1 | 1–8 | 2026-12-14 | RFC 6585, RFC 9111, RFC 5861, IETF rate-limit-headers draft, Nginx `limit_req`/`upstream`/`proxy` modules, AWS ELB (ALB/NLB), AWS API Gateway, Kubernetes Gateway API, GitHub Actions (OIDC + environments), OCI image-spec, Docker build best practices, Kubernetes Deployment/ReplicaSet/Service/probes/virtual IPs — full list per topic in `docs/topic-catalog.json` |

## Review Batches

Review in batches small enough to finish and record honestly. Each batch should
produce one linked review note or PR with sources, corrections, and dates.

| Batch | Categories | Topics | Focus |
|---|---|---|---|
| 1 — **done 2026-12-14** | A | 1–8 | Rate limiting, caching, balancing, proxies, gateways, CI/CD, Docker, Kubernetes |
| 2 | A | 9–16 | Discovery, circuit breakers, timeouts, retries, backoff, idempotency, queues, pub/sub |
| 3 | A | 17–24 | Event-driven, transactions, sagas, DLQs, cron, WebSockets, polling, SSE |
| 4 | B | 25–32 | Indexing, queries, N+1, pools, replicas, sharding, partitioning, replication |
| 5 | B | 33–40 | Leader election, CAP, consistency, locking, races, deadlocks |
| 6 | B | 41–50 | Memory, GC, threads, backpressure, scaling, CDN, caching |
| 7 | C | 51–58 | Feature flags, deployments, rollbacks, health, monitoring |
| 8 | C | 59–66 | Logging, tracing, metrics, alerts, SLOs, SLIs, error budgets, observability |
| 9 | D | 67–73 | Secrets, IAM, OAuth, JWT, TLS, encryption |
| 10 | D | 74–80 | WAF, DDoS, CORS, CSRF, SQL injection, XSS, SSRF |
| 11 | E/F | 81–88 | Migrations, schema versioning, DR, backups, failover, multi-region, chaos, cost |
| 12 | G/H | 89–103 | Serverless, latency, throughput, partitions, clock skew, DNS, protocols, webhooks, semver |
| 13 | I/J | 104–111 | IaC, Terraform, Helm, build caching, dependencies, incidents, on-call, postmortems |

## Per-Topic Checklist

- [ ] Read sections 2–23, not just the further-reading list.
- [ ] Identify the load-bearing claims (definitions, numbers, defaults, protocol
      behavior, vendor limits).
- [ ] Check each claim against an authoritative source (RFC, official docs,
      paper, source code, or reproducible test).
- [ ] Add sources to `primary_sources` with title, URL, and retrieval date.
- [ ] Correct or hedge unsupported claims; remove fabricated specifics.
- [ ] Verify section 24 links reach the intended document (not just a 200).
- [ ] Set `reviewed_at` and `review_status: verified` only when the batch is done.
- [ ] Regenerate the catalog and run the release validator.
- [ ] Record reviewer, scope, and corrections; do not claim review by someone
      who did not do it.

## What Counts as Evidence

| Claim type | Acceptable evidence |
|---|---|
| Protocol behavior | RFC / WHATWG / W3C specification |
| Vendor limit or default | Official vendor documentation, pinned version |
| Database behavior | Official docs or a reproducible local test |
| Arithmetic (SLO budgets, percentages) | Show the calculation and units |
| Security guidance | OWASP, CVE/NVD, vendor advisory, or a reproducible exploit test |
| Performance figures | Benchmark with hardware, version, workload, and date — otherwise hedge |

## Out of Scope

- Copy-editing alone is not a factual review.
- Link reachability alone is not a factual review.
- An LLM-generated summary is not an independent review.
- The synthetic case studies are training material and are not evidence about
  real systems.
