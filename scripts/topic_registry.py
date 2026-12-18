#!/usr/bin/env python3
"""Single source of truth for the topic library's scope.

Two tiers, deliberately kept separate:

- CANONICAL (1-111): the frozen original scope. Never renamed, removed,
  merged, or renumbered. Category totals for A-J are asserted unchanged.
- EXTENSION (112+): accepted proposals, appended only. Each entry needs a
  proposal record under docs/proposals/ before it lands here.

Every validation script, test module, the index generator and the UI read
this registry, so adding a topic means: write the doc, add one line to
EXTENSION, regenerate docs/topic-index.md.
"""

CANONICAL = {
    1: "Rate Limiting",
    2: "Caching",
    3: "Load Balancing",
    4: "Reverse Proxies",
    5: "API Gateways",
    6: "CI/CD",
    7: "Docker",
    8: "Kubernetes",
    9: "Service Discovery",
    10: "Circuit Breakers",
    11: "Timeouts",
    12: "Retries",
    13: "Exponential Backoff",
    14: "Idempotency",
    15: "Message Queues",
    16: "Pub/Sub",
    17: "Event-Driven Architecture",
    18: "Distributed Transactions",
    19: "Saga Pattern",
    20: "Dead Letter Queues",
    21: "Cron Jobs",
    22: "WebSockets",
    23: "Long Polling",
    24: "Server-Sent Events",
    25: "Database Indexing",
    26: "Query Optimization",
    27: "N+1 Queries",
    28: "Connection Pooling",
    29: "Read Replicas",
    30: "Sharding",
    31: "Partitioning",
    32: "Replication",
    33: "Leader Election",
    34: "CAP Theorem",
    35: "Eventual Consistency",
    36: "Optimistic Locking",
    37: "Pessimistic Locking",
    38: "Distributed Locks",
    39: "Race Conditions",
    40: "Deadlocks",
    41: "Memory Leaks",
    42: "Garbage Collection",
    43: "Thread Safety",
    44: "Backpressure",
    45: "Autoscaling",
    46: "Horizontal Scaling",
    47: "Vertical Scaling",
    48: "CDN",
    49: "Edge Caching",
    50: "Cache Invalidation",
    51: "Feature Flags",
    52: "Blue-Green Deployment",
    53: "Canary Releases",
    54: "Rolling Deployments",
    55: "Rollbacks",
    56: "Health Checks",
    57: "Liveness & Readiness Probes",
    58: "Monitoring",
    59: "Logging",
    60: "Distributed Tracing",
    61: "Metrics",
    62: "Alerts",
    63: "SLOs",
    64: "SLIs",
    65: "Error Budgets",
    66: "Observability",
    67: "Secrets Management",
    68: "IAM",
    69: "OAuth",
    70: "JWT Rotation",
    71: "TLS",
    72: "Encryption at Rest",
    73: "Encryption in Transit",
    74: "WAF",
    75: "DDoS Protection",
    76: "CORS",
    77: "CSRF",
    78: "SQL Injection",
    79: "XSS",
    80: "SSRF",
    81: "Database Migrations",
    82: "Schema Versioning",
    83: "Disaster Recovery",
    84: "Backups",
    85: "Failover",
    86: "Multi-Region Deployment",
    87: "Chaos Engineering",
    88: "Cost Optimization",
    89: "Cold Starts",
    90: "Serverless Limits",
    91: "Latency",
    92: "Throughput",
    93: "P99 Latency",
    94: "Tail Latency",
    95: "Network Partitions",
    96: "Clock Skew",
    97: "DNS",
    98: "TCP vs UDP",
    99: "HTTP/2 & HTTP/3",
    100: "gRPC",
    101: "Webhooks",
    102: "API Versioning",
    103: "Semantic Versioning",
    104: "Infrastructure as Code",
    105: "Terraform",
    106: "Helm Charts",
    107: "Build Caching",
    108: "Dependency Hell",
    109: "Production Incidents",
    110: "On-Call",
    111: "Postmortems",
}

# Accepted proposals, append-only. Proposal record: docs/proposals/112-121-ai-llm-systems.md
EXTENSION = {
    112: "Prompt Injection",
    113: "Retrieval-Augmented Generation",
    114: "Vector Databases",
    115: "Embedding Pipelines",
    116: "LLM Evaluation & Eval Gates",
    117: "LLM Cost & Token Budgets",
    118: "LLM Output Validation & Guardrails",
    119: "Agent Tool Safety",
    120: "Model Routing & Fallbacks",
    121: "LLM Streaming & Cancellation",
}

CATEGORY_NAMES = {
    "A": "Backend Architecture & API Engineering",
    "B": "Database Engineering & Distributed Systems",
    "C": "Deployment & Production Operations",
    "D": "Security Engineering",
    "E": "Database Lifecycle",
    "F": "Disaster Recovery & Reliability",
    "G": "Performance Engineering",
    "H": "Networking & Communication",
    "I": "Infrastructure & Build Engineering",
    "J": "Production Incident Management",
    "K": "AI & LLM Systems Engineering",
}

# Original scope's per-category totals — a regression here means someone
# renumbered or recategorized a canonical topic, which is never allowed.
CANONICAL_CATEGORY_TOTALS = {
    "A": 24,
    "B": 26,
    "C": 16,
    "D": 14,
    "E": 2,
    "F": 6,
    "G": 6,
    "H": 9,
    "I": 5,
    "J": 3,
}

CATEGORY_ORDER = list(CATEGORY_NAMES)

CANONICAL_COUNT = len(CANONICAL)


def all_topics() -> dict[int, str]:
    """Canonical + extension topics, keyed by stable topic number."""
    return {**CANONICAL, **EXTENSION}


def total() -> int:
    return CANONICAL_COUNT + len(EXTENSION)


def category_of(n: int) -> str:
    """Category for a topic number. 1-111 keep their original bands forever."""
    if n <= 24:
        return "A"
    if n <= 50:
        return "B"
    if n <= 66:
        return "C"
    if n <= 80:
        return "D"
    if n <= 82:
        return "E"
    if n <= 88:
        return "F"
    if n <= 94:
        return "G"
    if n <= 103:
        return "H"
    if n <= 108:
        return "I"
    if n <= 111:
        return "J"
    return "K"


def category_totals() -> dict[str, int]:
    totals: dict[str, int] = {}
    for n in all_topics():
        cat = category_of(n)
        totals[cat] = totals.get(cat, 0) + 1
    return totals
