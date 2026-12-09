<div align="center">

# Production Engineering Skills

**v2.0.0 hardening — 111 stable topics, a machine-readable catalog, and agent-neutral validation.**

[![Validate](https://github.com/ghanendrasahu/production-engineering/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/ghanendrasahu/production-engineering/actions/workflows/validate.yml)
[![CodeQL](https://github.com/ghanendrasahu/production-engineering/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/ghanendrasahu/production-engineering/actions/workflows/codeql.yml)
[![Latest release](https://img.shields.io/github/v/release/ghanendrasahu/production-engineering)](https://github.com/ghanendrasahu/production-engineering/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Issues](https://img.shields.io/github/issues/ghanendrasahu/production-engineering)](https://github.com/ghanendrasahu/production-engineering/issues)

An open-source production engineering knowledge base and reusable agent skill:
**111 deep topics** covering backend systems, distributed systems, databases,
deployment, security, reliability, performance, networking, infrastructure, and
incident management.

[Browse the catalog](docs/topic-catalog.md) · [Role bundles](docs/role-bundles.md) ·
[Install](#installation) · [Usage](docs/usage.md) · [Supported agents](docs/supported-agents.md)

</div>

---

> **Release status:** v2.0.0 is the current release. It was cut from `main`
> and published by the release workflow, which produces the bundle, SBOM,
> checksums, and build-provenance attestation. See
> [docs/releasing.md](docs/releasing.md) for the release process.

## Why This Exists

AI coding agents write code faster than ever. What they still miss is
**engineering judgment**: what to measure before optimizing, what fails at 3 AM,
what "works on my machine" hides, and which architecture is the simplest one
that meets the requirements.

This repository packages senior-staff-level reasoning — patterns, failure modes,
trade-offs, and checklists — into **agent-neutral Markdown** that is retrieved on
demand. Every topic says *when* to apply a pattern, *when not to*, and *how to
verify it worked*.

## Offline and Agent-Neutral

The core knowledge is plain Markdown. It works with **no agent at all**:

- **No runtime service.** No server, database, account, or telemetry.
- **No build step.** Read, grep, or print the files.
- **No agent required.** Agent integrations are optional conveniences.
- **No network at read time.** Clone once; use offline thereafter.

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git
cd production-engineering
ls .agents/skills/production-engineering/topics | head
```

Agent support (OpenCode, Claude Code, Codex, Cursor via context) is strictly
optional. See [docs/supported-agents.md](docs/supported-agents.md) for exactly
what has and has not been verified.

## What's Inside

| Surface | Detail |
|---|---|
| 111 topics, IDs 1–111 | Stable numbering and slugs; no renames or renumbering |
| 24-section topic docs | Mechanism → implementation → failure modes → testing → checklist |
| Machine-readable catalog | [`docs/topic-catalog.json`](docs/topic-catalog.json) + human view |
| 15 deep references | Architecture, backend, distributed systems, security, reliability, and more |
| 6 workflows | New service, readiness, performance, incident, security, architecture review |
| 4 templates | ADR, design doc, incident report, readiness checklist |
| Optional examples | FastAPI, RabbitMQ workers, AI agent orchestrator, database resilience |
| CI + security | Structure, catalog drift, agent suite, tests, CodeQL, SBOM, release provenance |

## Topic Catalog and Search

The catalog records the stable ID, title, category, path, difficulty, maturity,
roles, review status, and summary for every topic. Metadata is deliberately
conservative:

- `difficulty: intermediate`, `maturity: stable` — baseline assessment, not a review claim
- `review_status: needs-review`, `reviewed_at: null` — no per-topic review recorded
- `primary_sources: []` — empty until sources are independently verified

Search it offline:

```bash
python scripts/search_topics.py "rate limit"
python scripts/search_topics.py --role sre --category C
python scripts/search_topics.py idempotency --json
```

Or search the Markdown directly:

```bash
grep -ril "idempotency" .agents/skills/production-engineering/topics
```

Full catalog: [docs/topic-catalog.md](docs/topic-catalog.md) ·
Full index: [docs/topic-index.md](docs/topic-index.md) ·
JSON: [docs/topic-catalog.json](docs/topic-catalog.json).

## Role Bundles

Start with the function closest to your work, then narrow to 2–4 topics:

| Role | Bundle |
|---|---|
| Backend service engineer | [Backend bundle](docs/role-bundles.md#backend-service-engineer) |
| SRE / on-call | [SRE bundle](docs/role-bundles.md#sre--on-call) |
| Platform / DevOps | [Platform bundle](docs/role-bundles.md#platform--devops) |
| Database engineer | [Database bundle](docs/role-bundles.md#database-engineer) |
| Security engineer | [Security bundle](docs/role-bundles.md#security-engineer) |
| Performance engineer | [Performance bundle](docs/role-bundles.md#performance-engineer) |
| Network engineer | [Network bundle](docs/role-bundles.md#network-engineer) |
| Incident commander / manager | [Incident bundle](docs/role-bundles.md#incident-commander--engineering-manager) |
| AI / LLM application builder | [LLM bundle](docs/role-bundles.md#ai--llm-application-builder) |

## Validation CLI Quick Start

The repository ships a small, dependency-free validation CLI. It works offline
except where a test installs example packages.

```bash
# Structure and numbering (111 topics, 24 sections each)
python scripts/check_topic_coverage.py
python scripts/validate_skills.py

# Generated docs must match the source of truth
python scripts/generate_topic_index.py --check
python scripts/generate_topic_catalog.py --check

# Tests (install pytest first)
python -m pip install "pytest>=8,<9"
pytest tests/ -q

# Agent compatibility report (offline; JSON + Markdown)
python scripts/agent_compatibility_check.py \
  --json reports/agent.json \
  --markdown reports/agent.md \
  --commit "$(git rev-parse HEAD)"

# External links: parse offline by default; live probing is opt-in
python scripts/check_external_links.py --offline --json reports/links.json
```

Regenerate catalog and index after editing topics:

```bash
python scripts/generate_topic_catalog.py
python scripts/generate_topic_index.py
```

## Installation

### OpenCode

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git
cd production-engineering
# Project-local: OpenCode discovers .agents/skills/ automatically.
```

User-global install options are in [docs/installation.md](docs/installation.md).
The skill ID is `production-engineering`; invoke it with
`@production-engineering` or let it auto-activate from the description.

### Claude Code

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git
mkdir -p ~/.claude/skills/production-engineering
cp -r production-engineering/.agents/skills/production-engineering/. \
      ~/.claude/skills/production-engineering/
```

### Codex CLI / `.agents/skills` readers

Clone anywhere and let the agent discover `.agents/skills/` from the checkout,
or copy/symlink the skill directory into the agent's global skills path.

### Cursor / Cline / Windsurf / web chat

These have no native skill discovery in this repository's tested configuration.
Paste the specific topic Markdown into the project rules or chat context. The
documents are self-contained; relative links may not resolve when pasted alone.

Full details and caveats: [docs/installation.md](docs/installation.md) and
[docs/supported-agents.md](docs/supported-agents.md).

## Upgrade

```bash
cd production-engineering
git pull --ff-only
```

If you copied the skill into an agent directory, re-copy it after upgrading:

```bash
rm -rf ~/.claude/skills/production-engineering
cp -r .agents/skills/production-engineering ~/.claude/skills/
```

Pin to a release tag when reproducibility matters:

```bash
git fetch --tags
git checkout v2.0.0        # latest tagged release
```

Check [CHANGELOG.md](CHANGELOG.md) before jumping versions. The topic IDs are
stable; a catalog or documentation change does not renumber topics.

## Release Verification

Release artifacts are built by [`.github/workflows/release.yml`](.github/workflows/release.yml)
from a tag and include a ZIP bundle, an SPDX JSON SBOM, and `SHA256SUMS`.
The tagging and verification procedure is documented in
[docs/releasing.md](docs/releasing.md).

```bash
# 1. Verify checksums
sha256sum -c SHA256SUMS

# 2. Verify build provenance (GitHub CLI)
gh attestation verify production-engineering-v2.0.0.zip \
  --repo ghanendrasahu/production-engineering

# 3. Inspect the SBOM (any SPDX viewer or jq)
jq '.packages | length' sbom.spdx.json
```

If attestations are unavailable in your environment (for example, a private
mirror without GitHub Advanced Security), use the checksums and the recorded
workflow run. The limitation is documented in [SECURITY.md](SECURITY.md).

## Usage Examples

**Design review:**

> `@production-engineering Review this design: webhooks → Kafka → 3 consumers, Postgres outbox. CRITICAL/HIGH/MEDIUM per item, and the failure modes I must test before launch.`

**Incident triage:**

> `@production-engineering 5xx rate doubled after last night's deploy. p99 went 120ms → 900ms. Give me systematic triage steps with concrete queries, fastest-first.`

**Production readiness:**

> `@production-engineering Run the production readiness checklist on this FastAPI service. What blocks ship?`

**RAG / LLM pipelines:**

> `@production-engineering Design a RAG ingestion pipeline for 50k docs/day — queue choice, idempotency, DLQ, cost controls, eval gates.`

**Performance:**

> `@production-engineering EXPLAIN ANALYZE this plan and fix the N+1. Then tell me the p99 floor I can promise.`

## Decision Framework

Every recommendation is classified before it is made:

| Class | Meaning |
| --- | --- |
| **CRITICAL** | Security, correctness, availability — fix before ship |
| **HIGH** | Required for safe production use |
| **MEDIUM** | Conditional on scale/workload ("at >N RPS…") |
| **LOW** | Optional polish |
| **NOT APPLICABLE** | Unneeded — do not raise it |

Prefer the simplest architecture that meets requirements: no Kubernetes/Kafka/Redis
"just in case"; no caching without invalidation; no retries without idempotency;
no locks without TTL + fencing. The skill exists to make agents say **less but
better**.

## Repository Architecture

```
.agents/skills/production-engineering/
├── SKILL.md                 # activation contract, decision framework, safety rules
├── topics/                  # 111 topic docs, NNN-slug.md, 24 sections each
├── references/              # 15 deep references
├── workflows/               # 6 playbooks
└── templates/               # ADR, design doc, incident report, readiness checklist
docs/                        # catalog, index, role bundles, agents, review matrix, policy, release runbook
examples/                    # FastAPI, RabbitMQ workers, AI agent orchestrator, DB resilience
scripts/                      # validation, catalog, search, agent suite, link checker
tests/                       # pytest suite (structure, catalog, links, agents, examples)
.github/workflows/            # validate, CodeQL, dependency review, SBOM, scan, release, links
audit/                       # v2.0.0 hardening audit
```

## Security and Supply Chain

- **No credentials in the tree.** Tests fail CI if a credential-like pattern appears.
- **Least-privilege workflows.** Each workflow declares only the permissions it needs.
- **Pinned dependencies.** Actions use full commit SHAs; example images use tag + digest.
- **Static analysis and review.** CodeQL for Python; dependency review on pull requests.
- **Release integrity.** SBOM, SHA-256 checksums, and build provenance attestations.
- **Honest limitations.** Some controls require repository settings (code scanning,
  dependency graph, attestations) that a mirror may not have. See [SECURITY.md](SECURITY.md).
- **Dependency policy:** [docs/dependency-policy.md](docs/dependency-policy.md).

Report vulnerabilities privately via [SECURITY.md](SECURITY.md), never a public issue.

## CI and Maintenance

| Workflow | Trigger | Blocking? |
|---|---|---|
| `validate.yml` | push to `main`, pull requests | ✅ required checks |
| `codeql.yml` | push/PR to `main`, weekly | advisory code scanning |
| `dependency-review.yml` | pull requests | high/critical dependency changes |
| `external-link-check.yml` | weekly, relevant pushes/PRs | ❌ warn-only |
| `container-scan.yml` | example changes, weekly | advisory scan |
| `sbom.yml` | release published, manual | advisory artifact |
| `release.yml` | `v*` tags | release publication |

Required branch-protection checks remain
`Topic coverage + skill structure` and
`Example validation (FastAPI + agent orchestrator)`.

## Contributing

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git
cd production-engineering
python -m pip install "pytest>=8,<9"
python scripts/check_topic_coverage.py    # 111/111 expected
python scripts/validate_skills.py         # 0 problems expected
python scripts/generate_topic_catalog.py --check
pytest tests/ -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) ·
[SUPPORT.md](SUPPORT.md) · issue templates · [discussions](https://github.com/ghanendrasahu/production-engineering/discussions).

## Roadmap

- **v1.2.0** — previous release: governance, live Docker CI, review matrix, DB resilience example.
- **v2.0.0** — current release: machine-readable catalog, agent compatibility suite,
  external-link reporting, security/supply-chain workflows, CI quality, documentation
  hardening, example improvements. See [audit/v2.0.0-audit.md](audit/v2.0.0-audit.md).
- **Later** — new topics via the proposal process, localization, community bundles.

## Version and Changelog

Current tagged release: **v2.0.0** — see [CHANGELOG.md](CHANGELOG.md),
[releases](https://github.com/ghanendrasahu/production-engineering/releases), and
[docs/releasing.md](docs/releasing.md) for the versioning policy.

## License

[MIT](LICENSE) — © 2026 Ghanendra Sahu. Use it, fork it, ship with it, teach with it.

## Acknowledgements

- The **SRE book and workbook** (Google) — the source of the SLO/error-budget framing.
- **Anthropic** — skill format and agent integration conventions this library targets.
- **The PostgreSQL, RabbitMQ, Kubernetes, Prometheus, OpenTelemetry, and Apache Kafka communities** — the machinery these topics describe.
- **OWASP** — the security content stands on the OWASP corpus.
- Everyone who issues feedback, PRs, and correction notices.

## Maintainer

**Ghanendra Sahu** — [github.com/ghanendrasahu](https://github.com/ghanendrasahu).
Communication: [GitHub Discussions](https://github.com/ghanendrasahu/production-engineering/discussions)
and [Issues](https://github.com/ghanendrasahu/production-engineering/issues).
Security matters: [SECURITY.md](SECURITY.md).
