# Localization (i18n) Workflow

Status: **pt-BR topics 1–5 shipped as a spike** — machine-assisted drafts, still
**pending native-speaker review** (tracked in issue
[#15](https://github.com/ghanendrasahu/production-engineering/issues/15)). The
spike proves the layout and review loop; it is not a reviewed locale. `es`, `de`,
and `hi` remain open and untranslated. English remains the single source of
truth. A translation is a contribution, not a fork: it is reviewed,
drift-checked, and explicitly scoped.

## Layout (per locale)

```text
docs/i18n/<lang>/
  README.md                 # locale status, translators, review state
  topics/NNN-slug.md        # translated topic, same 24-section shape
```

`<lang>` uses BCP-47 tags (`pt-BR`, `es`, `de`, `hi`). Do not translate
`docs/topic-catalog.json` entries in place; locale catalogs, when they exist,
are generated per-locale and never replace the English catalog that the CLI
and release validator read.

## Workflow

1. **Claim a batch.** Comment on issue #15 naming the locale and topic IDs
   (first batch: pt-BR, topics 1–5, shipped as a spike).
2. **Branch from `main`.** `docs/i18n/<lang>/topics/NNN-slug.md`, keeping
   filenames, section numbers/headings structure, code fences, and links.
3. **Translate prose; keep terms of art.** See the glossary below. Code,
   commands, identifiers, URLs, and file paths are not translated.
4. **Keep shape.** Same 24 sections, roughly ±10% line count vs the English
   source at submission time (a drift tripwire, not a quality claim).
5. **Review.** A fluent reviewer checks meaning, numbers, and imperatives
   ("must"/"never"). Machine translation alone is not submittable; MT-assisted
   drafts require explicit human review and disclosure in the PR.
6. **Validate.** Relative links still resolve from the translated location;
   frontmatter `title:` stays the English title unless a locale title was
   agreed (IDs/slugs never change). Run `python scripts/validate_release.py`
   and note that it validates the English tree — locale checks are PR-time
   review until a CI locale job exists.
7. **Record state honestly.** The locale README lists translated IDs,
   reviewer, and date. Untranslated topics are listed as untranslated, never
   silently machine-filled.

## Tooling decision

| Option | Decision |
|---|---|
| Community PRs per topic | **Chosen.** Zero infrastructure, reviewable per topic, honest scope. |
| Crowdin | Deferred. Only if demand and a funded account owner materialize. |
| Weblate | Not justified at current size/ops capacity. |
| Machine translation only | Rejected as a submission path; violates the no-placeholder rule. |

## Glossary (terms of art stay English)

These terms are used identically in all locales. Do not transliterate them;
a translator may add a one-line native gloss on first use in a topic.

| Term | Meaning in this library |
|---|---|
| SLO / SLI | Service-level objective / indicator |
| error budget | Allowed failure budget within an SLO window |
| p99 / p95 | Percentile latency |
| DLQ | Dead-letter queue |
| idempotency | Same request applied twice has the same effect as once |
| backpressure | Downstream load signal that throttles upstream senders |
| fencing | Token/epoch check preventing a stale lock holder from acting |
| quorum | Majority agreement among replicas |
| readiness / liveness | `readyz` (can serve) vs `healthz` (process alive) probes |
| circuit breaker | Fail-fast guard after repeated downstream failures |
| fan-out | One operation amplified into many downstream calls |
| tail latency | High-percentile (slow) end of the latency distribution |

## What blocks starting

Nothing technical. The pt-BR spike (topics 1–5) has drafts in
`docs/i18n/pt-BR/` and still needs a native speaker to review them before the
locale can be called shippable. `es`, `de`, and `hi` have no owner yet; issue
#15 needs a volunteer per locale and a reviewer for each batch. Until a review
lands, the shipped pt-BR topics are spike-quality drafts, not a translation
claim.
