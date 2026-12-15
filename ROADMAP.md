# Roadmap

Production Engineering Skills is a stable, offline-first knowledge library.
This roadmap records direction, not dates. No date here is a commitment.

## Current: v2.1.0

Offline tooling and release-integrity release:

- Zero-dependency `pe_cli` package (`python -m pe_cli`, console script
  `production-engineering`) with list/search/show/export/validate/roles.
- Release validator, filtered deterministic bundle, in-ZIP and sidecar
  manifests, changelog-driven release notes, SBOM, checksums, attestations.
- Node.js example port (zero npm dependencies), live Postgres CI job,
  hardened RabbitMQ/AI-agent/FastAPI/database examples.
- Community files, synthetic case studies, localization workflow, and
  honest source-verification records.

## Next

| Item | Tracking | Notes |
|---|---|---|
| Independent per-topic source review | [`docs/source-review-backlog.md`](docs/source-review-backlog.md) (issue #14 closed after batch 1) | Batch review against primary sources; record `primary_sources`/`reviewed_at` only when done |
| Localization (first language) | Issue #15 (closed after the pt-BR spike), [`docs/localization.md`](docs/localization.md) | Volunteer-led pt-BR first; glossary keeps terms of art in English |
| Additional runnable examples | Issue #16 (closed) | Only when CI-verifiable locally or on GitHub-hosted runners |
| Live agent runtime runs | [`docs/supported-agents.md`](docs/supported-agents.md) | Recorded via `--runtime-tested` only after a real session; offline suite stays the default |
| Real (anonymized) case studies | Issue #18 (closed — submissions still welcome) | Replaces synthetic training examples only with verified submissions |

## Principles

- **Stability first.** Topic IDs 1–111, titles, slugs, and categories do not
  change. New topics are 112+ and a MINOR release.
- **Offline by default.** Core Markdown and the CLI need no network, account,
  or third-party dependency.
- **No fabricated verification.** Review, runtime, link, and benchmark claims
  are recorded only when evidenced; see
  [`docs/source-verification.md`](docs/source-verification.md).
- **Examples must run.** Every example has tests or a CI job; Docker proofs
  run on GitHub-hosted CI when local Docker is unavailable.

## Not planned

- A hosted service, telemetry, or accounts.
- Renaming/renumbering topics or breaking catalog field names within v2.
- Bulk-flipping `review_status` to `verified` without per-topic review.
