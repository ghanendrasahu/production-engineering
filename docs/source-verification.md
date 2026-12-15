# Source Verification and Review Status

Status as of 2026-12-14: **all 111 topics are structurally verified; 8 topics
(topics 1–8, "batch 1") have a recorded source review; no human external
reviewer has signed off on any topic.**

This page is deliberately conservative. It separates what the repository can
prove from what a reviewer still needs to do.

## Current Counts

| Review state | Topics | Evidence |
|---|---:|---|
| `review_status: verified` | 8 | batch 1 (topics 1–8), `reviewed_at: 2026-12-14`, `primary_sources` recorded |
| `review_status: needs-review` | 103 | `docs/topic-catalog.json` |
| `review_status: unreviewed` | 0 | not used in the current catalog |
| `reviewed_at` non-null | 8 | batch 1 review date |
| `primary_sources` non-empty | 8 | batch 1 source lists |

These counts are checked against the catalog by the release gate
(`scripts/validate_release.py` → `source verification doc`), so a later review
batch that changes the catalog without updating this table fails the build
instead of silently going stale. The release validator warns when topics remain
`needs-review`; that is expected for the 103 topics outside batch 1 and is not
a release blocker.

## What Has Been Verified

These checks are programmatic and reproducible:

- **Structure** — 111 files, numbering `1..111`, unique filenames, stable
  titles, 24 required sections, balanced code fences, no placeholder markers.
- **Skill contract** — `SKILL.md` frontmatter, activation guidance, decision
  framework, and CRITICAL/HIGH severity language.
- **Catalog schema** — required fields and allowed values, unique IDs and paths,
  every path exists, `primary_sources` entries shaped as
  `{title, url, retrieved}`.
- **Internal links** — relative Markdown links resolve in the repository.
- **Generated docs** — `docs/topic-index.md` and `docs/topic-catalog.json` match
  their generators.
- **External links** — reachability is probed by a warn-only weekly workflow;
  this is **not** a fact-check and a 200 response does not validate a claim.
- **Recorded corrections** — the 2026-11-08 pass recorded specific corrections
  (SLO arithmetic, SRE burn-rate windows, SSE reference, dead URLs); see
  [`docs/review-matrix.md`](review-matrix.md). These are repository records, not
  an independent human review.
- **Batch 1 source review (2026-12-14)** — topics 1–8 were checked against
  primary sources (RFCs, official vendor and project documentation). Five
  factual corrections were applied and recorded in
  [`docs/review-matrix.md`](review-matrix.md). This was an **AI-assisted**
  verification pass; it has not been countersigned by a human expert.

## What Has Not Been Verified

- 103 topics (9–111) have not been checked against primary sources.
- No external reviewer, translator, or domain expert has signed off on any
  topic, including the batch 1 topics.
- Batch 1 covered the load-bearing claims in sections 2–23. The narrative
  production scenarios and the illustrative latency/QPS figures inside those
  8 topics are **not** line-by-line fact-checked.
- Section 24 link *reachability* was not re-verified for the batch 1 topics;
  the external-link workflow remains warn-only.
- The agent compatibility suite now records live sessions for OpenCode, Codex
  CLI, and GitHub Copilot CLI, but **not** for Claude Code (its CLI reports no
  credit) or Cursor (not installed).

## Review Metadata Process

When a reviewer completes a topic:

1. Add authoritative sources to `primary_sources` (URL, title, retrieval date).
2. Set `reviewed_at` to the ISO date of the review.
3. Set `review_status` to `verified` only after checking the claims in sections
   2–23, not just the links.
4. Regenerate the catalog: `python scripts/generate_topic_catalog.py`.
5. Record the reviewer, scope, and corrections in `docs/review-matrix.md` or a
   linked review note.
6. Run `python scripts/validate_release.py` and the test suite.

Until then, leave `review_status: needs-review`, `reviewed_at: null`, and
`primary_sources: []`. Do not invent a review, a reviewer, or a source.

The recorded review metadata is kept in `REVIEWED_TOPICS` inside
`scripts/generate_topic_catalog.py`, which is the single source of truth for
the catalog. Editing `docs/topic-catalog.json` by hand will fail the CI drift
gate.

## Backlog

The batch plan and checklist live in
[`docs/source-review-backlog.md`](source-review-backlog.md). Issue
[#14](https://github.com/ghanendrasahu/production-engineering/issues/14) tracked
the review *workflow* and was closed after batch 1 demonstrated it
end-to-end; batches 2–13 remain to be done and are tracked in that backlog
file.
