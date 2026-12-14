# Topic Catalog

Machine-readable source: [`docs/topic-catalog.json`](topic-catalog.json). Both files are generated from the topic frontmatter by `scripts/generate_topic_catalog.py` and checked for drift in CI.

## Metadata policy

Defaults are deliberately conservative. Topics listed in `REVIEWED_TOPICS` in the generator carry their recorded review metadata; every other topic keeps these values:

| Field | Default | Meaning |
|---|---|---|
| `difficulty` | `intermediate` | Not individually assessed |
| `maturity` | `stable` | Structurally stable; content review may still be pending |
| `review_status` | `needs-review` | No independent review recorded; `REVIEWED_TOPICS` topics are `verified` |
| `reviewed_at` | `null` | No review date recorded; verified topics carry their review date |
| `primary_sources` | `[]` | Empty until sources are independently verified; verified topics list title, URL, and retrieval date |

`roles` are derived from category ownership and stable topic titles. They describe which functions usually own the topic; they are not claims about required experience.

**Do not treat this catalog as a fact-check record.** It records structure, review state, and the sources checked — not the full review narrative.

## All topics (111)

| ID | Title | Category | Difficulty | Maturity | Review | Roles |
|---|---|---|---|---|---|---|
| 1 | [Rate Limiting](../.agents/skills/production-engineering/topics/001-rate-limiting.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, software-engineer |
| 2 | [Caching](../.agents/skills/production-engineering/topics/002-caching.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, software-engineer |
| 3 | [Load Balancing](../.agents/skills/production-engineering/topics/003-load-balancing.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, software-engineer |
| 4 | [Reverse Proxies](../.agents/skills/production-engineering/topics/004-reverse-proxies.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, software-engineer |
| 5 | [API Gateways](../.agents/skills/production-engineering/topics/005-api-gateways.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, software-engineer |
| 6 | [CI/CD](../.agents/skills/production-engineering/topics/006-ci-cd.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, software-engineer |
| 7 | [Docker](../.agents/skills/production-engineering/topics/007-docker.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, software-engineer |
| 8 | [Kubernetes](../.agents/skills/production-engineering/topics/008-kubernetes.md) | A — Backend Architecture & API Engineering | intermediate | stable | verified | backend-engineer, platform-engineer, software-engineer |
| 9 | [Service Discovery](../.agents/skills/production-engineering/topics/009-service-discovery.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 10 | [Circuit Breakers](../.agents/skills/production-engineering/topics/010-circuit-breakers.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 11 | [Timeouts](../.agents/skills/production-engineering/topics/011-timeouts.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 12 | [Retries](../.agents/skills/production-engineering/topics/012-retries.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 13 | [Exponential Backoff](../.agents/skills/production-engineering/topics/013-exponential-backoff.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 14 | [Idempotency](../.agents/skills/production-engineering/topics/014-idempotency.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 15 | [Message Queues](../.agents/skills/production-engineering/topics/015-message-queues.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 16 | [Pub/Sub](../.agents/skills/production-engineering/topics/016-pub-sub.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 17 | [Event-Driven Architecture](../.agents/skills/production-engineering/topics/017-event-driven-architecture.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 18 | [Distributed Transactions](../.agents/skills/production-engineering/topics/018-distributed-transactions.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 19 | [Saga Pattern](../.agents/skills/production-engineering/topics/019-saga-pattern.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 20 | [Dead Letter Queues](../.agents/skills/production-engineering/topics/020-dead-letter-queues.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 21 | [Cron Jobs](../.agents/skills/production-engineering/topics/021-cron-jobs.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 22 | [WebSockets](../.agents/skills/production-engineering/topics/022-websockets.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 23 | [Long Polling](../.agents/skills/production-engineering/topics/023-long-polling.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 24 | [Server-Sent Events](../.agents/skills/production-engineering/topics/024-server-sent-events.md) | A — Backend Architecture & API Engineering | intermediate | stable | needs-review | backend-engineer, software-engineer |
| 25 | [Database Indexing](../.agents/skills/production-engineering/topics/025-database-indexing.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 26 | [Query Optimization](../.agents/skills/production-engineering/topics/026-query-optimization.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 27 | [N+1 Queries](../.agents/skills/production-engineering/topics/027-n-plus-1-queries.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 28 | [Connection Pooling](../.agents/skills/production-engineering/topics/028-connection-pooling.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 29 | [Read Replicas](../.agents/skills/production-engineering/topics/029-read-replicas.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 30 | [Sharding](../.agents/skills/production-engineering/topics/030-sharding.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 31 | [Partitioning](../.agents/skills/production-engineering/topics/031-partitioning.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 32 | [Replication](../.agents/skills/production-engineering/topics/032-replication.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 33 | [Leader Election](../.agents/skills/production-engineering/topics/033-leader-election.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 34 | [CAP Theorem](../.agents/skills/production-engineering/topics/034-cap-theorem.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 35 | [Eventual Consistency](../.agents/skills/production-engineering/topics/035-eventual-consistency.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 36 | [Optimistic Locking](../.agents/skills/production-engineering/topics/036-optimistic-locking.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 37 | [Pessimistic Locking](../.agents/skills/production-engineering/topics/037-pessimistic-locking.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 38 | [Distributed Locks](../.agents/skills/production-engineering/topics/038-distributed-locks.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 39 | [Race Conditions](../.agents/skills/production-engineering/topics/039-race-conditions.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 40 | [Deadlocks](../.agents/skills/production-engineering/topics/040-deadlocks.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 41 | [Memory Leaks](../.agents/skills/production-engineering/topics/041-memory-leaks.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 42 | [Garbage Collection](../.agents/skills/production-engineering/topics/042-garbage-collection.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 43 | [Thread Safety](../.agents/skills/production-engineering/topics/043-thread-safety.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 44 | [Backpressure](../.agents/skills/production-engineering/topics/044-backpressure.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 45 | [Autoscaling](../.agents/skills/production-engineering/topics/045-autoscaling.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 46 | [Horizontal Scaling](../.agents/skills/production-engineering/topics/046-horizontal-scaling.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 47 | [Vertical Scaling](../.agents/skills/production-engineering/topics/047-vertical-scaling.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 48 | [CDN](../.agents/skills/production-engineering/topics/048-cdn.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 49 | [Edge Caching](../.agents/skills/production-engineering/topics/049-edge-caching.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 50 | [Cache Invalidation](../.agents/skills/production-engineering/topics/050-cache-invalidation.md) | B — Database Engineering & Distributed Systems | intermediate | stable | needs-review | backend-engineer, database-engineer, software-engineer |
| 51 | [Feature Flags](../.agents/skills/production-engineering/topics/051-feature-flags.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 52 | [Blue-Green Deployment](../.agents/skills/production-engineering/topics/052-blue-green-deployment.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 53 | [Canary Releases](../.agents/skills/production-engineering/topics/053-canary-releases.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 54 | [Rolling Deployments](../.agents/skills/production-engineering/topics/054-rolling-deployments.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 55 | [Rollbacks](../.agents/skills/production-engineering/topics/055-rollbacks.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 56 | [Health Checks](../.agents/skills/production-engineering/topics/056-health-checks.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 57 | [Liveness & Readiness Probes](../.agents/skills/production-engineering/topics/057-liveness-and-readiness-probes.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 58 | [Monitoring](../.agents/skills/production-engineering/topics/058-monitoring.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 59 | [Logging](../.agents/skills/production-engineering/topics/059-logging.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 60 | [Distributed Tracing](../.agents/skills/production-engineering/topics/060-distributed-tracing.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 61 | [Metrics](../.agents/skills/production-engineering/topics/061-metrics.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 62 | [Alerts](../.agents/skills/production-engineering/topics/062-alerts.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 63 | [SLOs](../.agents/skills/production-engineering/topics/063-slos.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 64 | [SLIs](../.agents/skills/production-engineering/topics/064-slis.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 65 | [Error Budgets](../.agents/skills/production-engineering/topics/065-error-budgets.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 66 | [Observability](../.agents/skills/production-engineering/topics/066-observability.md) | C — Deployment & Production Operations | intermediate | stable | needs-review | platform-engineer, software-engineer, sre |
| 67 | [Secrets Management](../.agents/skills/production-engineering/topics/067-secrets-management.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 68 | [IAM](../.agents/skills/production-engineering/topics/068-iam.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 69 | [OAuth](../.agents/skills/production-engineering/topics/069-oauth.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 70 | [JWT Rotation](../.agents/skills/production-engineering/topics/070-jwt-rotation.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 71 | [TLS](../.agents/skills/production-engineering/topics/071-tls.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 72 | [Encryption at Rest](../.agents/skills/production-engineering/topics/072-encryption-at-rest.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 73 | [Encryption in Transit](../.agents/skills/production-engineering/topics/073-encryption-in-transit.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 74 | [WAF](../.agents/skills/production-engineering/topics/074-waf.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 75 | [DDoS Protection](../.agents/skills/production-engineering/topics/075-ddos-protection.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 76 | [CORS](../.agents/skills/production-engineering/topics/076-cors.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 77 | [CSRF](../.agents/skills/production-engineering/topics/077-csrf.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 78 | [SQL Injection](../.agents/skills/production-engineering/topics/078-sql-injection.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 79 | [XSS](../.agents/skills/production-engineering/topics/079-xss.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 80 | [SSRF](../.agents/skills/production-engineering/topics/080-ssrf.md) | D — Security Engineering | intermediate | stable | needs-review | backend-engineer, security-engineer |
| 81 | [Database Migrations](../.agents/skills/production-engineering/topics/081-database-migrations.md) | E — Database Lifecycle | intermediate | stable | needs-review | backend-engineer, database-engineer |
| 82 | [Schema Versioning](../.agents/skills/production-engineering/topics/082-schema-versioning.md) | E — Database Lifecycle | intermediate | stable | needs-review | backend-engineer, database-engineer |
| 83 | [Disaster Recovery](../.agents/skills/production-engineering/topics/083-disaster-recovery.md) | F — Disaster Recovery & Reliability | intermediate | stable | needs-review | platform-engineer, sre |
| 84 | [Backups](../.agents/skills/production-engineering/topics/084-backups.md) | F — Disaster Recovery & Reliability | intermediate | stable | needs-review | platform-engineer, sre |
| 85 | [Failover](../.agents/skills/production-engineering/topics/085-failover.md) | F — Disaster Recovery & Reliability | intermediate | stable | needs-review | platform-engineer, sre |
| 86 | [Multi-Region Deployment](../.agents/skills/production-engineering/topics/086-multi-region-deployment.md) | F — Disaster Recovery & Reliability | intermediate | stable | needs-review | platform-engineer, sre |
| 87 | [Chaos Engineering](../.agents/skills/production-engineering/topics/087-chaos-engineering.md) | F — Disaster Recovery & Reliability | intermediate | stable | needs-review | platform-engineer, sre |
| 88 | [Cost Optimization](../.agents/skills/production-engineering/topics/088-cost-optimization.md) | F — Disaster Recovery & Reliability | intermediate | stable | needs-review | platform-engineer, sre |
| 89 | [Cold Starts](../.agents/skills/production-engineering/topics/089-cold-starts.md) | G — Performance Engineering | intermediate | stable | needs-review | backend-engineer, performance-engineer |
| 90 | [Serverless Limits](../.agents/skills/production-engineering/topics/090-serverless-limits.md) | G — Performance Engineering | intermediate | stable | needs-review | backend-engineer, performance-engineer |
| 91 | [Latency](../.agents/skills/production-engineering/topics/091-latency.md) | G — Performance Engineering | intermediate | stable | needs-review | backend-engineer, performance-engineer |
| 92 | [Throughput](../.agents/skills/production-engineering/topics/092-throughput.md) | G — Performance Engineering | intermediate | stable | needs-review | backend-engineer, performance-engineer |
| 93 | [P99 Latency](../.agents/skills/production-engineering/topics/093-p99-latency.md) | G — Performance Engineering | intermediate | stable | needs-review | backend-engineer, performance-engineer |
| 94 | [Tail Latency](../.agents/skills/production-engineering/topics/094-tail-latency.md) | G — Performance Engineering | intermediate | stable | needs-review | backend-engineer, performance-engineer |
| 95 | [Network Partitions](../.agents/skills/production-engineering/topics/095-network-partitions.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 96 | [Clock Skew](../.agents/skills/production-engineering/topics/096-clock-skew.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 97 | [DNS](../.agents/skills/production-engineering/topics/097-dns.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 98 | [TCP vs UDP](../.agents/skills/production-engineering/topics/098-tcp-vs-udp.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 99 | [HTTP/2 & HTTP/3](../.agents/skills/production-engineering/topics/099-http-2-and-http-3.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 100 | [gRPC](../.agents/skills/production-engineering/topics/100-grpc.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 101 | [Webhooks](../.agents/skills/production-engineering/topics/101-webhooks.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 102 | [API Versioning](../.agents/skills/production-engineering/topics/102-api-versioning.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 103 | [Semantic Versioning](../.agents/skills/production-engineering/topics/103-semantic-versioning.md) | H — Networking & Communication | intermediate | stable | needs-review | backend-engineer, network-engineer |
| 104 | [Infrastructure as Code](../.agents/skills/production-engineering/topics/104-infrastructure-as-code.md) | I — Infrastructure & Build Engineering | intermediate | stable | needs-review | devops-engineer, platform-engineer |
| 105 | [Terraform](../.agents/skills/production-engineering/topics/105-terraform.md) | I — Infrastructure & Build Engineering | intermediate | stable | needs-review | devops-engineer, platform-engineer |
| 106 | [Helm Charts](../.agents/skills/production-engineering/topics/106-helm-charts.md) | I — Infrastructure & Build Engineering | intermediate | stable | needs-review | devops-engineer, platform-engineer |
| 107 | [Build Caching](../.agents/skills/production-engineering/topics/107-build-caching.md) | I — Infrastructure & Build Engineering | intermediate | stable | needs-review | devops-engineer, platform-engineer |
| 108 | [Dependency Hell](../.agents/skills/production-engineering/topics/108-dependency-hell.md) | I — Infrastructure & Build Engineering | intermediate | stable | needs-review | devops-engineer, platform-engineer |
| 109 | [Production Incidents](../.agents/skills/production-engineering/topics/109-production-incidents.md) | J — Production Incident Management | intermediate | stable | needs-review | engineering-manager, incident-commander, sre |
| 110 | [On-Call](../.agents/skills/production-engineering/topics/110-on-call.md) | J — Production Incident Management | intermediate | stable | needs-review | engineering-manager, incident-commander, sre |
| 111 | [Postmortems](../.agents/skills/production-engineering/topics/111-postmortems.md) | J — Production Incident Management | intermediate | stable | needs-review | engineering-manager, incident-commander, sre |

## Role bundles

See [`docs/role-bundles.md`](role-bundles.md) for topic sets grouped by role.
