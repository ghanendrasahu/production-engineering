# Issue and Pull Request Triage

How maintainers keep the tracker honest and responsive. Best-effort; see
[SUPPORT.md](../SUPPORT.md) for response expectations.

## Labels

| Label | Use |
|---|---|
| `bug` | Wrong/outdated claim, broken link in content, broken script behavior |
| `documentation` | Docs, wording, examples prose |
| `enhancement` | New capability within the stable 111-topic scope |
| `proposal` | New topic (112+) or new example — needs RFC-style discussion first |
| `testing` | Tests, validators, CI |
| `compatibility` | Agent install/discovery/runtime reports |
| `security` | **Pointer only** — never put exploitable detail in a public issue; use [SECURITY.md](../SECURITY.md) |
| `good first issue` | Scoped, well-described starter work |
| `help wanted` | Larger work where maintainer guidance is available |
| `needs-review` | Awaiting human review (also the catalog `review_status` value) |
| `duplicate` | Same as an existing issue/PR; link the original |
| `wontfix` | Declined, with a reason | 

Repository label definitions live in [`.github/labels.yml`](../.github/labels.yml)
when present; otherwise use GitHub defaults and this table as the norm.

## Triage flow

1. **Reproduce / read.** For bugs: exact file, command, and expected vs actual.
   For factual claims: the claim, and a primary source if one is offered.
2. **Classify.** Apply labels; set milestone only for release-targeted work.
3. **Decide.** `accepted` (work planned), `needs-info` (asked a question),
   `duplicate`, or `wontfix` with a one-paragraph reason.
4. **Size.** If it fits a first contribution, add `good first issue` and make
   the acceptance criteria explicit (files, validation commands, expected output).

## Pull requests

- CI must be green; required checks are
  `Topic coverage + skill structure` and
  `Example validation (FastAPI + agent orchestrator)`.
- Topic changes must not rename/renumber IDs 1–111 or break the 24-section shape.
- Regenerate catalog/index after topic edits; run `scripts/validate_release.py`.
- Examples must include tests or a CI-verifiable run; Docker proofs that cannot
  run locally must be noted and left to GitHub-hosted CI.
- Never claim a live agent runtime session, independent review, or benchmark
  that did not happen. See [`docs/source-verification.md`](source-verification.md).
- Conventional, atomic commits as `ghanendrasahu` for maintainer-authored work;
  contributors keep their own identity. No co-author trailers required.

## Security reports

Do not triage exploits in public. Acknowledge privately per
[SECURITY.md](../SECURITY.md) targets (acknowledge ≤7 days, triage ≤14 days),
then fix forward on `main` with a PATCH release when appropriate.
