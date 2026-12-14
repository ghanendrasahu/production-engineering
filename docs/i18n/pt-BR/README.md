# pt-BR — Brazilian Portuguese locale

Status: **spike — topics 1–5 translated** (issue
[#15](https://github.com/ghanendrasahu/production-engineering/issues/15)).
This batch proves the layout and the review workflow; it is not a claim that the
locale is complete or reviewed.

- **Translator note:** machine-assisted translation, pending native review.
- **Review state:** pending native-speaker review. Machine translation alone is
  not submittable; per [the localization workflow](../../localization.md), this
  draft needs a fluent reviewer to check meaning, numbers, and imperatives
  ("must"/"never") before it can be treated as shippable prose.

English remains the single source of truth. `docs/topic-catalog.json` is not
translated; this directory holds prose only.

## Translated topics

| ID | File | English title | Review state |
|---|---|---|---|
| 1 | [topics/001-rate-limiting.md](topics/001-rate-limiting.md) | Rate Limiting | machine-assisted, pending native-speaker review |
| 2 | [topics/002-caching.md](topics/002-caching.md) | Caching | machine-assisted, pending native-speaker review |
| 3 | [topics/003-load-balancing.md](topics/003-load-balancing.md) | Load Balancing | machine-assisted, pending native-speaker review |
| 4 | [topics/004-reverse-proxies.md](topics/004-reverse-proxies.md) | Reverse Proxies | machine-assisted, pending native-speaker review |
| 5 | [topics/005-api-gateways.md](topics/005-api-gateways.md) | API Gateways | machine-assisted, pending native-speaker review |

## Untranslated topics

Topics 6–111 are untranslated. They are not machine-filled; read the English
source under `.agents/skills/production-engineering/topics/`.

## Conventions for this locale

- The 24-section shape, code fences, links, and filenames match the English
  topic 1:1; only prose is translated.
- Terms of art stay English — `token bucket`, `circuit breaker`, `ETag`,
  `max-age`, `backpressure`, `SLO`, `idempotency`, and the glossary terms in
  [the localization doc](../../localization.md).
- Frontmatter `title:` keeps the English canonical title so IDs, slugs, and
  cross-topic references stay stable; the translated title appears in the H1.
- Relative links point back to the English skill tree, so the translated file
  does not become a second source of truth.
