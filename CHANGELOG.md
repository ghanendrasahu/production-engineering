# Changelog

All notable changes to this project are documented here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Batch-1 source review** — topics 1–8 were checked against primary sources
  (RFCs, official vendor and project documentation). The review metadata is
  recorded in `REVIEWED_TOPICS` inside `scripts/generate_topic_catalog.py` and
  flows into `docs/topic-catalog.json` and `docs/topic-catalog.md`. Five
  factual corrections were applied to topics 001, 003, and 007; see
  [`docs/review-matrix.md`](docs/review-matrix.md). This was an **AI-assisted**
  pass and has **not** been countersigned by a human expert.
- **pt-BR localization spike** — `docs/i18n/pt-BR/` carries the locale guide
  and translations of topics 1–5, keeping the English section structure, code
  blocks, and terms of art. Machine-assisted, pending native-speaker review.
- **Manual release path** — `.github/workflows/release.yml` accepts
  `workflow_dispatch` with a `version` input, so the idempotent build/attest/
  publish path can be verified without pushing a tag. A `republish` input is
  required before an already-published release's assets are replaced, and the
  release tag is pinned to the commit that was actually built.

### Fixed

- **CLI CSV export** — `pe_cli export --format csv` no longer fails on topics
  whose `primary_sources` are objects; each source renders as `title <url>`.
- **Catalog validation** — `pe_cli validate` now checks the shape of every
  `primary_sources` entry (a non-empty string, or an object with `title`,
  `url`, and `retrieved`).
- **Container image findings** — the distributed-systems example image clears
  the OS package and pip-vendored dependency findings that the Trivy scan
  reported, and the scan workflow now reports zero open code-scanning alerts.

### Not Verified in This Change

- Live agent sessions are only claimed when explicitly recorded; see
  [`docs/agent-test-results.md`](docs/agent-test-results.md) for the current
  matrix. Claude Code has no recorded session (the local CLI reports no
  credit) and Cursor is not installed.
- Batch 1 covered the load-bearing claims in topics 1–8. The remaining 103
  topics are still `review_status: needs-review` with empty `primary_sources`,
  and no human expert has countersigned the 8 that are recorded.
- External links are checked for reachability by a warn-only workflow; a 200
  response is not a fact-check.

## [2.1.0] — 2026-12-09

> Release engineering and offline tooling release. No topic IDs, titles, slugs,
> categories, or catalog field names were renamed or renumbered from 2.0.0.

### Added

- **Offline CLI** — `pe_cli/` with `list`, `search`, `show`, `export`,
  `validate`, `roles`, and `version`; JSON, Markdown, and CSV export; console
  entry point `production-engineering`; no third-party dependencies. The
  legacy `scripts/search_topics.py` interface remains as a wrapper.
- **Release validator** — `scripts/validate_release.py` checks topic count and
  numbering, skill structure, generated index/catalog drift, relative links,
  secrets, machine-local paths, version metadata, and release-workflow
  guardrails. Blocking findings and warnings are reported separately in
  human-readable, JSON, and Markdown forms. Tests cover each category.
- **Filtered release bundle** — `scripts/build_release_bundle.py` excludes
  tests, caches, credentials, local databases, and build output; adds an
  in-ZIP manifest and a sidecar manifest with source commit, build timestamp,
  topic count, payload digest, final ZIP SHA-256, and validation status.
- **Changelog-driven release notes** — `scripts/release_notes.py` includes
  verification and upgrade instructions instead of GitHub-generated notes.
- **Node.js example port** — `examples/node-service/` implements health,
  readiness, metrics, idempotency, request limits, structured logs, timeouts,
  graceful shutdown, a zero-dependency test suite, and a digest-pinned
  non-root Dockerfile.
- **Live Postgres CI job** — `Postgres integration (docker compose)` runs the
  database-resilience proofs against the compose stack.
- **Community and maintenance files** — `MAINTAINERS.md`, `CODEOWNERS`,
  `ROADMAP.md`, triage guidance, release checklist, v2 issue/PR templates, and
  label configuration.
- **Review and localization preparation** — `docs/source-verification.md`,
  `docs/source-review-backlog.md`, synthetic training case studies,
  translation workflow/style guide/glossary, and locale-ready structure.

### Changed

- **Release workflow** now validates the tagged tree before building, produces
  a filtered bundle, manifest, validation report, SPDX SBOM, changelog notes,
  and checksums, attests every published asset, and publishes with
  `--notes-file`. It still refuses tags that are not SemVer or not ancestors
  of `main`.
- **FastAPI example** adds a per-request deadline (504), Docker packaging with
  a read-only root filesystem, non-root user, dropped capabilities, healthcheck,
  and documented environment settings.
- **RabbitMQ example** adds a thread-safe producer channel, readiness endpoint,
  bounded exponential connection retries, poison-message handling, delivery
  backoff, graceful SIGTERM/SIGINT drain, and documented capacity assumptions.
- **AI agent example** adds default-deny tool dispatch, argument size limits,
  per-tool deadlines, post-charge budget checks, tool-call budgets, JSONL audit
  events with redaction, and duplicate-result replay.
- **Database example** adds deterministic schema reset, `DATABASE_DSN`, bounded
  startup backoff, and `--teardown`.
- **Dependency updates incorporated** — FastAPI 0.165.2, Uvicorn 0.55.0,
  Pika 1.5.1, pydantic-settings 2.16.4, psycopg 3.3.9, Python 3.13-slim example
  base image.
- **CI** adds release validation, Node tests and image build, a live Postgres
  job, CLI coverage, and a 75% coverage floor while preserving the required
  job names and the RabbitMQ integration job.

### Security

- Release assets include a manifest with payload and final ZIP SHA-256 values,
  `SHA256SUMS`, an SPDX SBOM, and build-provenance attestations.
- Example containers run as non-root where possible, drop capabilities, use
  read-only root filesystems (application containers), and keep published
  ports bound to `127.0.0.1`.
- Credential scanning and machine-local path checks are part of the release
  gate.

### Not Verified in This Change

> The statements in this section describe the state **at the 2.1.0 release**.
> Later changes are recorded in the `Unreleased` section above.

- No live OpenCode, Claude Code, or Codex session was run for this release;
  the agent suite remains offline structural/behavioral verification and the
  report must not be read as runtime proof.
- External links are checked for reachability by a warn-only workflow; a 200
  response is not a fact-check.
- All 111 topics remain `review_status: needs-review` with empty
  `primary_sources`; no independent human review is claimed.
- Case studies are synthetic training examples, not real incidents.
- Local Docker was unavailable in the implementation environment; Docker and
  Postgres jobs are verified by GitHub-hosted CI, not on the author's machine.

## [2.0.0] — 2026-12-09

> Released from `v2.0.0`; artifacts are built and attested by `.github/workflows/release.yml`.

### Added

- **Machine-readable topic catalog** — `docs/topic-catalog.json` and `docs/topic-catalog.md` generated from topic frontmatter; 111 entries with `id`, `title`, `category`, `path`, `difficulty`, `maturity`, `roles`, `primary_sources`, `reviewed_at`, `review_status`, `summary`; drift-checked in CI
- **Offline topic search CLI** — `scripts/search_topics.py` with keyword, role, and category filters
- **Role bundles** — `docs/role-bundles.md` with curated entry points for backend, SRE, platform, database, security, performance, network, incident, and LLM work
- **Agent compatibility suite (v2)** — structural + behavioral checks, per-agent criteria, pass/partial/manual status, tested-commit recording, JSON + Markdown reports (`scripts/agent_compatibility_check.py`)
- **External link checker + warn-only workflow** — section-24-only scanning, example/localhost exclusions, 403/429 reported as `restricted`, weekly schedule, 30-day artifact
- **Security workflows** — CodeQL (Python), dependency review, SBOM (SPDX JSON), container scan (Trivy/SARIF), release provenance attestations, least-privilege permissions
- **Dependency approval policy** — `docs/dependency-policy.md`
- **Dependency review and SBOM coverage** in `SECURITY.md`
- **Unit-test matrix** — Python 3.11 and 3.12 with coverage threshold, JUnit and JSON reports
- **FastAPI readiness check** — bounded DB probe; 503 when not ready; graceful shutdown
- **Audit record** — `audit/v2.0.0-audit.md` with verified vs. unverified scope

### Changed

- `validate.yml` keeps the two required job names while adding catalog drift, agent suite, offline link parse, concurrency cancellation, and pinned actions
- Example container images are pinned by digest (`python`, `rabbitmq`, `postgres`)
- Dependabot covers example Docker images and the database-resilience requirements
- `docs/supported-agents.md` now distinguishes **partial** (offline verified) from **manual** and never claims untested runtime support
- `docs/review-matrix.md` states external-link and per-topic review limits explicitly
- `README.md` rewritten for v2: offline/agent-neutral use, catalog/search, role bundles, release verification, upgrade, supply chain
- `CITATION.cff` abstract and keywords updated; version remains the latest tagged release (1.2.0)

### Security

- CodeQL and dependency review added; SBOM, checksums, and build provenance attached to releases
- Container scanning added for the example image
- Release workflows declare only the permissions they need
- `SECURITY.md` documents supported versions, scope, and controls that cannot run on unsupported repository plans

### Not Verified in This Change

- No live agent runtime session was executed; native agents remain `partial`
- Release workflow and build-provenance attestations run only for a `v*` tag;
  development CI does not exercise them
- CodeQL and Trivy findings are advisory; results are visible in the PR #28
  checks and summarized in `audit/v2.0.0-audit.md`
- Workstreams 1–3 of the original brief were not supplied and are tracked as follow-up

## [1.2.0] — 2026-11-09

### Added

- **CI: live Docker integration job** (`RabbitMQ integration (docker compose)`) — builds the stack, gates on producer health, asserts queues drain on happy path and failing jobs dead-letter after 5 redeliveries; always tears down; diagnostics on failure; 15-minute timeout
- **Branch protection on `main`** — required checks (`Topic coverage + skill structure`, `Example validation (FastAPI + agent orchestrator)`), 1 approving review + stale review dismissal, force pushes and deletions blocked; admins remain exempt (no lock-out path)
- **Agent compatibility suite** — `scripts/agent_compatibility_check.py` (17 structural checks; now a CI step); results published in `docs/agent-test-results.md` (OpenCode: runtime-registered in-session; Claude Code/Codex: structurally compatible; others: manual)
- **Database resilience example** — `examples/database-resilience/`: four live proofs (server-side `statement_timeout`, deadlock-victim retry, `ON CONFLICT DO NOTHING` replay safety, live-connection check), tested end-to-end with PASS on all four
- **docs** — `docs/troubleshooting.md`, request-flow diagram in `docs/skill-architecture.md`, `docs/localization.md` (i18n investigation), `docs/review-matrix.md` (all 111 topics: structure 111/111, links 111/111, 5 fact corrections applied)
- Issues updated with results: #14 (review matrix posted, left open for line-by-line work), #15 (localization plan)

### Changed

- **CI: actions pinned to commit SHAs** (checkout v7.0.1, setup-python v7.1.0); `timeout-minutes` on all jobs; compatibility check added to the validate job
- **Docs accuracy pass** — SLO error-budget arithmetic corrected to the SRE workbook figures (43.2 min/30d at 99.9%; 21.6 min at 99.95%); multi-window burn-rate pairing corrected (page: 14.4x over 1h/5m, 6x over 6h/30m; ticket: 1x over 3d/6h); SSRF Capital One figure hedged
- Dependabot reviewed and updated workflow for Python 3.12 + current example pins

### Security

- Docker Scout: **0 critical CVEs** across example images; only High/Medium/Low base-image OS package findings (cleared by the fresh slim base builds CI performs on every push)
- Full audit re-run: tracked files and all history blobs — zero credential-like patterns in current tree; prior v1.0.1 informational blob documented (no action needed)
- Composition hygiene: dev compose binds to 127.0.0.1 only; AMQP not published to host
- Dependabot + private vulnerability reporting + push protection confirmed enabled

### Fixed

- Agent compatibility checker no longer contains the security-test fragment literal (CI self-reference)
- `test_examples.py` regression causing CRLF/BOM artifacts in one topic file (normalized to LF repo-wide)

## [1.1.0] — 2026-11-08

_Note: v1.1.0's changes merged to main but no separate v1.1.0 tag was created; they are consolidated and released as v1.2.0._

### Added

- **Live example verification**, executed on real infrastructure (no mocks): FastAPI example — startup, `/healthz` `/readyz`, metrics exposition, 422 validation paths, idempotent replay, trace header, graceful shutdown. RabbitMQ stack via Docker — publish 20 jobs (queue drains to 0), failing job dead-lettered after 5 redeliveries (quorum `x-delivery-limit`), malformed message dead-lettered immediately, container logs confirm acks-after-work. AI-agent orchestrator — 9/9 harness checks (budgets, kill switch, approval gates, tool failure, timeout, idempotency)
- `tests/test_examples.py` (+10 tests) and a new `examples` CI job that runs it
- CI actions updated to `actions/checkout@v7` / `actions/setup-python@v7` (all Dependabot PRs reviewed against changelogs and merged)
- Community readiness: contribution categories with labels (`documentation`, `proposal`, `enhancement`, `testing`, `security`, `compatibility`), `docs/discussions.md`, `docs/supported-agents.md` rewritten with per-agent verification levels, README "Use Without an AI Agent", "Security & Trust" and "Community" sections
- 8 community backlog issues (#11–#18) with labels (`good first issue`, `help wanted`)

### Fixed

- **22 broken external reference URLs** in topic docs (404/wrong host), including an invalid RFC reference for SSE (now → WHATWG HTML SSE spec) — all further-reading links re-verified; only illustrative example hosts remain unreachable by design
- docker-compose now binds `8000` and `15672` to `127.0.0.1`; AMQP is no longer published to the host
- Example `Dockerfile` runs the app as a non-root `app` user; `restart: unless-stopped` added
- Agent orchestrator: per-step LLM timeout was hardcoded at 120s — now injectable via `llm_timeout_s`

### Security

- Full audit re-executed: tracked files (0 hits), all 212 history blobs (0 hits); compose port bindings tightened; example containers non-root
- INFORMATIONAL: the pre-fix `test_security.py` (blob `736ff86f3b`, v1.0.1) contained a generic workspace word and the local-part of the maintainer's public commit email (both already non-secret and public in git metadata). Not a credential; current tree avoids these literals; history rewrite not required

## [1.0.1] — 2026-11-08

### Security

- Dependabot configured for `github-actions` and both Python examples (weekly)
- GitHub security features enabled: secret scanning, push protection, Dependabot security updates, private vulnerability reporting (all verified via API)
- CI dependency install pinned (`pytest>=8,<9`); example requirements pinned with sane floor/ceiling ranges instead of unpinned
- New regression tests (`tests/test_security.py`): no secret-like patterns, no machine-local paths, CI stays least-privilege, `SECURITY.md` present — 19 additional tests, suite now 474
- README explicitly documents that the core knowledge is plain Markdown and works without any AI coding agent

### Changed

- None (no content or behavior changes to the 111 topics)

## [1.0.0] — 2026-11-08

First public release.

### Added

- 111 production engineering topics as individual, agent-consumable skill documents under `.agents/skills/production-engineering/topics/` (numbered 001–111, original scope preserved).
- OpenCode-compatible skill manifest `.agents/skills/production-engineering/SKILL.md` with decision framework, activation guidance, and workflow.
- 15 deep-reference files (incl. ai-engineering, database, networking, incident-management), 6 operational workflows, 4 templates, 111-topic documentation architecture.
- Project governance: MIT license, CONTRIBUTING, Code of Conduct (Contributor Covenant 2.1), SECURITY, SUPPORT, CITATION.cff.
- Docs: installation, usage, supported agents, skill architecture, topic index, FAQ.
- Examples: FastAPI skeleton, distributed systems (RabbitMQ) setup, AI agent systems.
- Validation tooling (`scripts/validate_skills.py`, `scripts/check_topic_coverage.py`, `scripts/generate_topic_index.py`) and a pytest suite.
- CI: GitHub Actions workflow running validation and tests on every push/PR.
