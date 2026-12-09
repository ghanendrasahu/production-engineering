# Source Verification and Review Status

Status as of 2026-12-09 (v2.1.0): **all 111 topics are structurally verified;
none has a recorded independent fact-check.** No human external reviewer has
signed off on any topic.

This page is deliberately conservative. It separates what the repository can
prove from what a reviewer still needs to do.

## Current Counts

| Review state | Topics | Evidence |
|---|---:|---|
| `review_status: verified` | 0 | no `reviewed_at` date and no `primary_sources` recorded |
| `review_status: needs-review` | 111 | `docs/topic-catalog.json` |
| `review_status: unreviewed` | 0 | not used in the v2.1 catalog |
| `reviewed_at` non-null | 0 | no per-topic review date |
| `primary_sources` non-empty | 0 | sources are not independently verified |

These counts are generated from the catalog, not asserted by hand. The release
validator warns when topics remain `needs-review`; that is expected for v2.1.0
and is not a release blocker.

## What Has Been Verified

These checks are programmatic and reproducible:

- **Structure** — 111 files, numbering `1..111`, unique filenames, stable
  titles, 24 required sections, balanced code fences, no placeholder markers.
- **Skill contract** — `SKILL.md` frontmatter, activation guidance, decision
  framework, and CRITICAL/HIGH severity language.
- **Catalog schema** — required fields and allowed values, unique IDs and paths,
  every path exists.
- **Internal links** — relative Markdown links resolve in the repository.
- **Generated docs** — `docs/topic-index.md` and `docs/topic-catalog.json` match
  their generators.
- **External links** — reachability is probed by a warn-only weekly workflow;
  this is **not** a fact-check and a 200 response does not validate a claim.
- **Recorded corrections** — the 2026-11-08 pass recorded specific corrections
  (SLO arithmetic, SRE burn-rate windows, SSE reference, dead URLs); see
  [`docs/review-matrix.md`](review-matrix.md). These are repository records, not
  an independent human review.

## What Has Not Been Verified

- No topic has been line-by-line fact-checked against primary sources in this
  release.
- No external reviewer, translator, or domain expert has signed off.
- Narrative incident stories and latency/QPS figures are illustrative unless a
  topic says otherwise.
- Reachable external URLs may still be wrong, stale, or misinterpreted.
- The agent compatibility suite is offline structural/behavioral checking; no
  live OpenCode, Claude Code, or Codex session is claimed.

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

## Backlog

The batch plan and checklist live in
[`docs/source-review-backlog.md`](source-review-backlog.md). The tracking issue
is [#14](https://github.com/ghanendrasahu/production-engineering/issues/14).
