<div align="center">

# Production Engineering Skills

**v2.1.0 — 111 stable topics, an offline CLI, a machine-readable catalog, and release artifacts you can verify.**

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
[CLI](docs/cli.md) · [Install](#installation) · [Usage](docs/usage.md) ·
[Supported agents](docs/supported-agents.md)

</div>

---

> **Release status:** v2.1.0 is the current release. It adds the offline CLI,
> release validator/manifest pipeline, Node.js example, and community docs.
> All 111 topic IDs, titles, slugs, and categories remain stable. The release
> workflow produces a filtered bundle, manifest, SBOM, checksums, and
> build-provenance attestations. See [docs/releasing.md](docs/releasing.md).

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
- **No third-party CLI dependencies.** The CLI is standard-library Python.

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git
cd production-engineering
ls .agents/skills/production-engineering/topics | head
python -m pe_cli search "connection pool"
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
| Offline CLI | `list`, `search`, `show`, `export`, `validate`, `roles`, `version` |
| 15 deep references | Architecture, backend, distributed systems, security, reliability, and more |
| 6 workflows | New service, readiness, performance, incident, security, architecture review |
| 4 templates | ADR, design doc, incident report, readiness checklist |
| Optional examples | FastAPI, RabbitMQ workers, AI agent orchestrator, database resilience, [Node.js service](examples/node-service/README.md) |
| CI + security | Structure, catalog drift, agent suite, tests, CodeQL, SBOM, release provenance |

## Install the CLI

The CLI is a zero-dependency package in this repository:

```bash
python -m pip install .
production-engineering version
production-engineering roles
```

Or run it without installing:

```bash
python -m pe_cli version
```

Python 3.11+ is required. The CLI never calls the network. Full command
reference: [docs/cli.md](docs/cli.md).

## Topic Catalog and Search

The catalog records the stable ID, title, category, path, difficulty, maturity,
roles, review status, and summary for every topic. Metadata is deliberately
conservative:

- `difficulty: intermediate`, `maturity: stable` — baseline assessment, not a review claim
- `review_status: needs-review`, `reviewed_at: null` — default for topics with no recorded review
- `primary_sources: []` — empty until sources are verified

Topics 1–8 (batch 1, reviewed 2026-12-14) carry `review_status: verified`,
a `reviewed_at` date, and `primary_sources` entries with title, URL, and
retrieval date. That review was AI-assisted and has not been countersigned by a
human expert — see [`docs/source-verification.md`](docs/source-verification.md).

Search and filter offline:

```bash
# Keyword search
python -m pe_cli search "rate limit"

# Filter by exact catalog role or category
python -m pe_cli list --role sre --category C

# Inspect one topic (metadata plus the full Markdown body)
python -m pe_cli show 14

# JSON for scripts
python -m pe_cli search idempotency --json --limit 5

# Legacy v2.0 interface still works
python scripts/search_topics.py "rate limit"
```

Export the catalog for dashboards or docs:

```bash
python -m pe_cli export --format json --output catalog.json
python -m pe_cli export --format markdown --bundle security
python -m pe_cli export --format csv --category J
```

Full catalog: [docs/topic-catalog.md](docs/topic-catalog.md) ·
Full index: [docs/topic-index.md](docs/topic-index.md) ·
JSON: [docs/topic-catalog.json](docs/topic-catalog.json).

## Role Bundles

Bundles are curated **starting points**, not reading assignments. Narrow to 2–4
topics for the task at hand.

| Role | CLI | Bundle |
|---|---|---|
| Backend service engineer | `roles --role backend` | [Backend](docs/role-bundles.md#backend-service-engineer) |
| SRE / on-call | `roles --role sre` | [SRE](docs/role-bundles.md#sre--on-call) |
| Platform / DevOps | `roles --role platform` | [Platform](docs/role-bundles.md#platform--devops) |
| Database engineer | `roles --role database` | [Database](docs/role-bundles.md#database-engineer) |
| Security engineer | `roles --role security` | [Security](docs/role-bundles.md#security-engineer) |
| Performance engineer | `roles --role performance` | [Performance](docs/role-bundles.md#performance-engineer) |
| Network engineer | `roles --role network` | [Network](docs/role-bundles.md#network-engineer) |
| Incident commander / manager | `roles --role incident` | [Incident](docs/role-bundles.md#incident-commander--engineering-manager) |
| AI / LLM application builder | `roles --role ai` | [LLM](docs/role-bundles.md#ai--llm-application-builder) |

```bash
python -m pe_cli roles                    # list bundles and counts
python -m pe_cli roles --role incident    # show the selected topics
```

## Validation CLI Quick Start

The repository ships offline validators for the library and for a release:

```bash
# Structure and numbering (111 topics, 24 sections each)
python scripts/check_topic_coverage.py
python scripts/validate_skills.py

# Generated docs must match the source of truth
python scripts/generate_topic_index.py --check
python scripts/generate_topic_catalog.py --check

# Full release gate (blocking vs warning categories)
python scripts/validate_release.py \
  --output reports/release-validation.json \
  --markdown reports/release-validation.md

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
git fetch --tags
git checkout v2.1.0
```

If you copied the skill into an agent directory, re-copy it after upgrading:

```bash
rm -rf ~/.claude/skills/production-engineering
cp -r .agents/skills/production-engineering ~/.claude/skills/
```

The v2.1.0 upgrade is additive: topic IDs and catalog field names are
unchanged. Reinstall the CLI if you used `pip install .`:

```bash
python -m pip install --upgrade .
```

Check [CHANGELOG.md](CHANGELOG.md) before jumping versions. The topic IDs are
stable; a catalog or documentation change does not renumber topics.

## Release Verification

Release artifacts are built by [`.github/workflows/release.yml`](.github/workflows/release.yml)
from a tag and include:

- `production-engineering-vX.Y.Z.zip` — filtered bundle (no tests/caches/credentials)
- `release-manifest.json` — source commit, build time, topic count, payload and ZIP SHA-256, validation status
- `release-validation.json` / `.md` — release-gate report
- `sbom.spdx.json` — SPDX JSON software bill of materials
- `SHA256SUMS` — checksums for every published asset
- `RELEASE_NOTES.md` — changelog, verification, and upgrade instructions

```bash
mkdir -p /tmp/verify-v2.1.0 && cd /tmp/verify-v2.1.0
gh release download v2.1.0 \
  --repo ghanendrasahu/production-engineering --dir .
sha256sum -c SHA256SUMS

gh attestation verify production-engineering-v2.1.0.zip \
  --repo ghanendrasahu/production-engineering

python - <<'PY'
import hashlib, json
manifest = json.load(open("release-manifest.json"))
digest = hashlib.sha256(open("production-engineering-v2.1.0.zip", "rb").read()).hexdigest()
assert manifest["artifact_sha256"] == digest
print("manifest digest matches ZIP")
PY

jq '.packages | length' sbom.spdx.json
unzip -l production-engineering-v2.1.0.zip | head
```

A checksum match proves integrity, not correctness. Attestation verification
proves which workflow and tag built the asset. If attestations are unavailable
in your environment (for example, a private mirror without the required
permissions), use the checksums and the recorded workflow run; the limitation
is documented in [SECURITY.md](SECURITY.md).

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
pe_cli/                      # zero-dependency offline CLI (list/search/show/export/validate/roles)
docs/                        # catalog, CLI, index, role bundles, agents, review, source verification
examples/                    # FastAPI, RabbitMQ, AI agent, DB resilience, Node.js
scripts/                      # validation, catalog, search, agent suite, links, release tooling
tests/                       # pytest suite (structure, catalog, CLI, links, agents, release, examples)
.github/workflows/            # validate, CodeQL, dependency review, SBOM, scan, release, links
audit/                       # v2.0.0 and v2.1.0 audit records
```

## Security and Supply Chain

- **No credentials in the tree.** Tests and the release gate fail on credential-like patterns.
- **Least-privilege workflows.** Each workflow declares only the permissions it needs.
- **Pinned dependencies.** Actions use full commit SHAs; example images use tag + digest.
- **Static analysis and review.** CodeQL for Python; dependency review on pull requests.
- **Release integrity.** Filtered bundle, manifest, SBOM, SHA-256 checksums, and build provenance attestations.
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
| `release.yml` | SemVer `v*.*.*` tags | release publication |

`validate.yml` includes the Python 3.11/3.12 matrix, release validation, Node
tests and image build, live RabbitMQ integration, and live Postgres integration.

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
python scripts/validate_release.py
pytest tests/ -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) ·
[SUPPORT.md](SUPPORT.md) · [MAINTAINERS.md](MAINTAINERS.md) ·
[docs/triage.md](docs/triage.md) · issue templates ·
[discussions](https://github.com/ghanendrasahu/production-engineering/discussions).

## Roadmap

- **v2.1.0** — current release: offline CLI, release validator/manifest,
  filtered artifacts, Node.js example, live Postgres CI, community docs,
  source-verification and localization preparation.
  See [audit/v2.1.0-audit.md](audit/v2.1.0-audit.md).
- **v2.0.0** — previous release: machine-readable catalog, agent compatibility
  suite, external-link reporting, security/supply-chain workflows, CI quality,
  documentation hardening, example improvements.
  See [audit/v2.0.0-audit.md](audit/v2.0.0-audit.md).
- **Later** — independent source review (#14), localization (#15), additional
  language ports (#16), case studies from real submissions (#18). See
  [ROADMAP.md](ROADMAP.md).

## Version and Changelog

Current tagged release: **v2.1.0** — see [CHANGELOG.md](CHANGELOG.md),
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
