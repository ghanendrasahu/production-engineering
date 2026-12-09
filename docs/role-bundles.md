# Role Bundles

Role bundles are **suggested entry points**, not reading assignments. The skill
works best when an agent loads 2–4 relevant topics for the task at hand — not an
entire bundle. Use these lists to choose a starting set, then retrieve narrowly.

Topic IDs are stable (1–111). Full links live in
[`docs/topic-catalog.md`](topic-catalog.md) and
[`docs/topic-index.md`](topic-index.md). Role membership is derived
conservatively in the catalog metadata; bundles below are curated starting
points and may overlap.

## Backend service engineer

Daily API/service work: correctness, failure handling, and deploy safety.

`1 Rate Limiting` · `2 Caching` · `3 Load Balancing` · `10 Circuit Breakers` ·
`11 Timeouts` · `12 Retries` · `14 Idempotency` · `25 Database Indexing` ·
`26 Query Optimization` · `28 Connection Pooling` · `44 Backpressure` ·
`56 Health Checks` · `57 Liveness & Readiness Probes` · `58 Monitoring` ·
`59 Logging` · `61 Metrics` · `63 SLOs` · `66 Observability` ·
`78 SQL Injection` · `79 XSS` · `80 SSRF`

## SRE / on-call

Detection, rollouts, recovery, and incident follow-through.

`51 Feature Flags` · `52 Blue-Green Deployment` · `53 Canary Releases` ·
`55 Rollbacks` · `56 Health Checks` · `57 Liveness & Readiness Probes` ·
`58 Monitoring` · `61 Metrics` · `62 Alerts` · `63 SLOs` · `64 SLIs` ·
`65 Error Budgets` · `66 Observability` · `83 Disaster Recovery` ·
`84 Backups` · `85 Failover` · `86 Multi-Region Deployment` ·
`87 Chaos Engineering` · `109 Production Incidents` · `110 On-Call` ·
`111 Postmortems`

## Platform / DevOps

Delivery pipeline, cluster, and infrastructure lifecycle.

`6 CI/CD` · `7 Docker` · `8 Kubernetes` · `45 Autoscaling` ·
`46 Horizontal Scaling` · `47 Vertical Scaling` · `48 CDN` ·
`51 Feature Flags` · `52 Blue-Green Deployment` · `53 Canary Releases` ·
`54 Rolling Deployments` · `55 Rollbacks` · `104 Infrastructure as Code` ·
`105 Terraform` · `106 Helm Charts` · `107 Build Caching` ·
`108 Dependency Hell`

## Database engineer

Schema, query, concurrency, and data-lifecycle work.

`25 Database Indexing` · `26 Query Optimization` · `27 N+1 Queries` ·
`28 Connection Pooling` · `29 Read Replicas` · `30 Sharding` ·
`31 Partitioning` · `32 Replication` · `36 Optimistic Locking` ·
`37 Pessimistic Locking` · `38 Distributed Locks` · `39 Race Conditions` ·
`40 Deadlocks` · `81 Database Migrations` · `82 Schema Versioning`

## Security engineer

Boundary controls, identity, encryption, and the OWASP injection classes.

`67 Secrets Management` · `68 IAM` · `69 OAuth` · `70 JWT Rotation` ·
`71 TLS` · `72 Encryption at Rest` · `73 Encryption in Transit` · `74 WAF` ·
`75 DDoS Protection` · `76 CORS` · `77 CSRF` · `78 SQL Injection` ·
`79 XSS` · `80 SSRF`

## Performance engineer

Measure first, then bound and optimize the slow path.

`2 Caching` · `25 Database Indexing` · `26 Query Optimization` ·
`27 N+1 Queries` · `44 Backpressure` · `49 Edge Caching` · `89 Cold Starts` ·
`90 Serverless Limits` · `91 Latency` · `92 Throughput` · `93 P99 Latency` ·
`94 Tail Latency`

## Network engineer

Traffic path, naming, protocols, and API contracts.

`3 Load Balancing` · `4 Reverse Proxies` · `5 API Gateways` ·
`9 Service Discovery` · `48 CDN` · `49 Edge Caching` · `97 DNS` ·
`98 TCP vs UDP` · `99 HTTP/2 & HTTP/3` · `100 gRPC` · `101 Webhooks` ·
`102 API Versioning`

## Incident commander / engineering manager

Severity, communication, and learning from failure.

`62 Alerts` · `63 SLOs` · `65 Error Budgets` · `109 Production Incidents` ·
`110 On-Call` · `111 Postmortems`

## AI / LLM application builder

This library has no topic dedicated to model training. For production LLM and
RAG systems, start from the reliability and cost controls that apply to any
expensive dependency:

`1 Rate Limiting` · `2 Caching` · `11 Timeouts` · `12 Retries` ·
`14 Idempotency` · `15 Message Queues` · `20 Dead Letter Queues` ·
`21 Cron Jobs` · `44 Backpressure` · `56 Health Checks` · `58 Monitoring` ·
`61 Metrics` · `62 Alerts` · `63 SLOs` · `67 Secrets Management` ·
`88 Cost Optimization` · `90 Serverless Limits`

## Choosing a bundle

1. Pick the bundle closest to the work, then cut it down to 2–4 topics.
2. Read sections 7/8 (when / when not) before applying anything.
3. Cross-check with `#109–#111` when the change can page someone.
4. Use the [catalog](topic-catalog.md) for metadata; do not treat role labels as
   claims about required experience.
