"""Application-type checklist data for the optional Streamlit UI."""

from __future__ import annotations

from typing import TypedDict


class ChecklistItem(TypedDict):
    id: str
    text: str
    severity: str
    evidence: str


BASELINE: tuple[ChecklistItem, ...] = (
    {"id": "scope-01", "text": "Owner, users, supported environments, and production purpose are documented.", "severity": "HIGH", "evidence": "README, service catalog entry, or design doc"},
    {"id": "scope-02", "text": "Success metrics, SLOs or acceptance criteria, and capacity assumptions are written down.", "severity": "HIGH", "evidence": "SLO or acceptance document with measurable targets"},
    {"id": "design-01", "text": "The design is the simplest option that satisfies the stated requirements.", "severity": "HIGH", "evidence": "Architecture diagram and ADR for non-obvious decisions"},
    {"id": "design-02", "text": "Trust boundaries, data flows, dependencies, and failure domains are identified.", "severity": "CRITICAL", "evidence": "Data-flow or threat model diagram"},
    {"id": "correct-01", "text": "Inputs are validated at the boundary and domain invariants are enforced server-side.", "severity": "CRITICAL", "evidence": "Request schemas, constraints, and negative tests"},
    {"id": "correct-02", "text": "Duplicate, concurrent, replayed, and out-of-order operations have defined behavior.", "severity": "HIGH", "evidence": "Idempotency keys, constraints, version checks, or concurrency tests"},
    {"id": "failure-01", "text": "Every external dependency has connect/read deadlines and a defined degraded behavior.", "severity": "CRITICAL", "evidence": "Timeout configuration and dependency-down tests"},
    {"id": "failure-02", "text": "Retries are bounded, jittered, limited to transient failures, and safe for the operation.", "severity": "HIGH", "evidence": "Retry policy plus idempotency proof"},
    {"id": "resource-01", "text": "Queues, pools, payloads, concurrency, storage, and retries are bounded.", "severity": "HIGH", "evidence": "Configured limits and saturation/load-test results"},
    {"id": "security-01", "text": "Authentication and authorization are enforced at every sensitive entry point.", "severity": "CRITICAL", "evidence": "Authorization matrix and bypass tests"},
    {"id": "security-02", "text": "Secrets come from an approved manager; logs, traces, errors, and artifacts redact sensitive data.", "severity": "CRITICAL", "evidence": "Secret scan and redaction test output"},
    {"id": "security-03", "text": "Dependency, container, supply-chain, and applicable OWASP risks are reviewed.", "severity": "HIGH", "evidence": "SCA/SAST/DAST or equivalent report"},
    {"id": "data-01", "text": "Data classification, retention, deletion, backup, and recovery responsibilities are defined.", "severity": "HIGH", "evidence": "Data inventory and restore or deletion test"},
    {"id": "observe-01", "text": "Logs are structured and correlated with a request, job, or trace identifier.", "severity": "HIGH", "evidence": "Sample logs and correlation test"},
    {"id": "observe-02", "text": "Metrics, dashboards, alerts, and runbooks cover traffic, errors, latency, and saturation.", "severity": "HIGH", "evidence": "Dashboard links, alert rules, and runbook"},
    {"id": "release-01", "text": "CI validates tests, security, configuration, migrations, and reproducible builds.", "severity": "HIGH", "evidence": "Green pipeline run"},
    {"id": "release-02", "text": "Deployment, rollback, feature-disable, and configuration-recovery paths are tested.", "severity": "CRITICAL", "evidence": "Rollback or kill-switch drill with elapsed time"},
    {"id": "ops-01", "text": "An owner and on-call path exist; runbooks cover the first response to likely failures.", "severity": "HIGH", "evidence": "Service catalog, escalation path, and runbook"},
    {"id": "ops-02", "text": "Open risks have an owner, due date, severity, and explicit acceptance when deferred.", "severity": "HIGH", "evidence": "Signed review with risk register"},
)

PROFILES: dict[str, tuple[ChecklistItem, ...]] = {
    "Web / API": (
        {"id": "web-01", "text": "TLS, security headers, CORS/CSRF policy, request-size limits, and rate limits are configured.", "severity": "HIGH", "evidence": "Gateway config and integration tests"},
        {"id": "web-02", "text": "Health, readiness, graceful shutdown, and dependency behavior are correct.", "severity": "HIGH", "evidence": "Probe tests and termination drill"},
        {"id": "web-03", "text": "API contract, pagination, versioning, error format, and compatibility policy are documented.", "severity": "HIGH", "evidence": "OpenAPI/schema diff and contract tests"},
        {"id": "web-04", "text": "Database transactions, migrations, connection pools, and query performance are production-tested.", "severity": "HIGH", "evidence": "Migration rehearsal and query/load results"},
    ),
    "Frontend / SPA": (
        {"id": "frontend-01", "text": "Authentication state, token storage, route authorization, and logout behavior are secure.", "severity": "CRITICAL", "evidence": "Browser security tests and threat model"},
        {"id": "frontend-02", "text": "Accessible keyboard, screen-reader, contrast, responsive, and error states are tested.", "severity": "HIGH", "evidence": "Accessibility and browser test report"},
        {"id": "frontend-03", "text": "Content security policy, dependency pinning, source-map policy, and XSS-safe rendering are reviewed.", "severity": "HIGH", "evidence": "Headers, bundle scan, and security review"},
        {"id": "frontend-04", "text": "Core user flows work on supported browsers and degrade clearly when APIs or networks fail.", "severity": "HIGH", "evidence": "Browser matrix and offline/slow-network tests"},
    ),
    "Mobile": (
        {"id": "mobile-01", "text": "Supported OS versions, device constraints, permissions, and offline behavior are defined.", "severity": "HIGH", "evidence": "Support matrix and device test results"},
        {"id": "mobile-02", "text": "Secrets are not embedded in the app; transport, certificate, and local data protections are reviewed.", "severity": "CRITICAL", "evidence": "Mobile security scan and decompiled artifact review"},
        {"id": "mobile-03", "text": "Crashes, ANRs, startup time, battery/network use, and privacy events are observable.", "severity": "HIGH", "evidence": "Crash dashboard and performance profile"},
        {"id": "mobile-04", "text": "Store release, staged rollout, forced upgrade, rollback, and data migration paths are tested.", "severity": "HIGH", "evidence": "Staged-release runbook and migration test"},
    ),
    "Desktop": (
        {"id": "desktop-01", "text": "Installer, updater, signing, permissions, uninstall, and rollback behavior are defined.", "severity": "HIGH", "evidence": "Signed artifact and update drill"},
        {"id": "desktop-02", "text": "Local files, credentials, IPC, plugins, and OS integration follow least privilege.", "severity": "CRITICAL", "evidence": "Threat model and platform security tests"},
        {"id": "desktop-03", "text": "Supported OS versions, offline operation, corrupted state, and recovery are tested.", "severity": "HIGH", "evidence": "Platform matrix and recovery test"},
    ),
    "CLI / Library / SDK": (
        {"id": "cli-01", "text": "Command/API compatibility, exit codes, error messages, and configuration precedence are documented.", "severity": "HIGH", "evidence": "Contract tests and compatibility matrix"},
        {"id": "cli-02", "text": "Destructive operations require safe defaults, explicit confirmation, dry-run, or an undo path.", "severity": "CRITICAL", "evidence": "Destructive-command tests"},
        {"id": "cli-03", "text": "Packages are reproducible, signed or provenance-attested, and tested against supported runtimes.", "severity": "HIGH", "evidence": "Build provenance and compatibility CI"},
    ),
    "Worker / Scheduled Job": (
        {"id": "worker-01", "text": "Jobs are idempotent, retry-safe, bounded by deadline, and protected from overlapping execution.", "severity": "CRITICAL", "evidence": "Replay, timeout, and overlap tests"},
        {"id": "worker-02", "text": "Queue depth, age, concurrency, poison messages, and dead-letter/redrive behavior are observable.", "severity": "HIGH", "evidence": "Queue dashboard and DLQ drill"},
        {"id": "worker-03", "text": "Shutdown drains or safely abandons work, and a stuck job cannot block all progress.", "severity": "HIGH", "evidence": "Termination and starvation tests"},
    ),
    "Event-Driven / Webhook": (
        {"id": "event-01", "text": "Events are authenticated, schema-versioned, replay-safe, and retained for the required window.", "severity": "CRITICAL", "evidence": "Signature, schema, and replay tests"},
        {"id": "event-02", "text": "At-least-once delivery, ordering assumptions, duplicate handling, DLQ, and redrive are explicit.", "severity": "HIGH", "evidence": "Failure-path integration test"},
        {"id": "event-03", "text": "Producer and consumer changes are backward-compatible during rolling deployment.", "severity": "HIGH", "evidence": "Compatibility matrix and rollout test"},
    ),
    "Data / ML / LLM": (
        {"id": "ai-01", "text": "Data lineage, consent, retention, evaluation data, and model/provider governance are documented.", "severity": "CRITICAL", "evidence": "Data inventory and model card or review"},
        {"id": "ai-02", "text": "Prompt injection, output validation, tool authorization, privacy, and tenant isolation are tested.", "severity": "CRITICAL", "evidence": "Adversarial and authorization test report"},
        {"id": "ai-03", "text": "Token/cost budgets, provider limits, latency, quality evals, and fallback behavior are bounded.", "severity": "HIGH", "evidence": "Budget dashboard and eval-gate report"},
        {"id": "ai-04", "text": "Model, prompt, data, embedding, index, and policy versions support rollback and reproducibility.", "severity": "HIGH", "evidence": "Version manifest and rollback drill"},
    ),
    "Serverless / Function": (
        {"id": "serverless-01", "text": "Timeout, memory, concurrency, payload, ephemeral storage, and execution limits are configured.", "severity": "HIGH", "evidence": "Function configuration and load test"},
        {"id": "serverless-02", "text": "Cold starts, retries, duplicate invocation, partial failure, and event age are handled.", "severity": "HIGH", "evidence": "Failure and burst tests"},
        {"id": "serverless-03", "text": "IAM, environment secrets, logs, tracing, cost alarms, and deployment aliases are configured.", "severity": "CRITICAL", "evidence": "IAM review and deployment/cost dashboards"},
    ),
    "Infrastructure / Platform": (
        {"id": "infra-01", "text": "Infrastructure is declarative, reviewed, state-backed-up, and safe to plan/apply repeatedly.", "severity": "CRITICAL", "evidence": "IaC plan, state backup, and policy checks"},
        {"id": "infra-02", "text": "Least-privilege IAM, network boundaries, encryption, drift detection, and audit logs are enabled.", "severity": "CRITICAL", "evidence": "Cloud/security posture report"},
        {"id": "infra-03", "text": "Capacity, quotas, failover, disaster recovery, and restore procedures are rehearsed.", "severity": "HIGH", "evidence": "Capacity model and recovery drill"},
    ),
}


def checklist_for(profile: str) -> tuple[ChecklistItem, ...]:
    return BASELINE + PROFILES[profile]


def markdown_for(profile: str, checked: set[str]) -> str:
    lines = [
        f"# Application Readiness Checklist — {profile}",
        "",
        "Complete each item with evidence. Mark NOT APPLICABLE only with a reason.",
        "",
    ]
    for section, items in (("Universal baseline", BASELINE), (profile, PROFILES[profile])):
        lines.extend([f"## {section}", ""])
        for item in items:
            mark = "x" if item["id"] in checked else " "
            lines.append(f"- [{mark}] **{item['severity']}** {item['text']}")
            lines.append(f"  - Evidence: {item['evidence']}")
        lines.append("")
    completed = len(checked.intersection({i["id"] for i in checklist_for(profile)}))
    lines.extend([
        "## Review record",
        "",
        f"- Completed: {completed}/{len(checklist_for(profile))}",
        "- Verdict: SHIP / SHIP WITH FIXES / DO NOT SHIP",
        "- Reviewer: ____________________",
        "- Date: ____________________",
        "- Accepted risks and owners: ____________________",
        "",
    ])
    return "\n".join(lines)
