# Offline CLI

`pe_cli` is a zero-dependency Python CLI for discovering, inspecting, exporting,
and validating the topic library. It reads `docs/topic-catalog.json` and the
skill Markdown directly. It never calls the network.

## Install or Run

From a checkout:

```bash
python -m pe_cli version
```

Install the console entry point (optional):

```bash
python -m pip install .
production-engineering version
```

The legacy v2.0 wrapper remains available:

```bash
python scripts/search_topics.py "rate limit"
```

Python 3.11+ is required. There are no third-party runtime dependencies.

## Commands

### `list`

List catalog entries with optional filters.

```bash
python -m pe_cli list
python -m pe_cli list --role sre --category C
python -m pe_cli list --bundle incident --json
python -m pe_cli list --limit 5
```

| Flag | Meaning |
|---|---|
| `--role` | exact catalog role, e.g. `sre`, `backend-engineer` |
| `--bundle` | curated bundle, e.g. `backend`, `incident` |
| `--category` | category letter `A`–`J` |
| `--limit N` | maximum results; `0` (default) means all |
| `--json` | emit a JSON array |

Expected output: one line per topic with ID, title, category, roles, and path,
then a count. JSON output is the full catalog entry objects.

### `search`

Deterministic keyword search over title, summary, and roles. The query is
optional; with no query it behaves like `list` with a default limit of 10.

```bash
python -m pe_cli search "rate limit"
python -m pe_cli search idempotency --json --limit 5
python -m pe_cli search --role security --limit 50
```

No match is not an error: human output prints `no matching topics` and exits 0.
JSON output prints `[]`.

### `show`

Show one topic by stable ID. The default human output includes metadata and the
full Markdown body. Use `--metadata-only` for just the catalog row.

```bash
python -m pe_cli show 14
python -m pe_cli show 14 --metadata-only
python -m pe_cli show 14 --json --body
```

An unknown ID prints an error to stderr and exits 1.

### `export`

Export filtered catalog entries as JSON (default), Markdown, or CSV.

```bash
python -m pe_cli export --format json --output catalog.json
python -m pe_cli export --format markdown --bundle security
python -m pe_cli export --format csv --category J --output incidents.csv
```

`--output -` writes to stdout. When writing a file, a one-line summary goes to
stderr so pipelines can keep stdout clean.

CSV columns: `id`, `title`, `category`, `path`, `difficulty`, `maturity`,
`roles` (`;`-joined), `primary_sources` (`;`-joined), `reviewed_at`,
`review_status`, `summary`.

`primary_sources` entries are objects (`{title, url, retrieved}`) for reviewed
topics; each renders as `title <url>`. A topic with no recorded review has an
empty `primary_sources` list and therefore an empty cell. A plain-string
entry, if one is ever added, is rendered verbatim.

### `validate`

Fast offline integrity check used by contributors and scripts:

```bash
python -m pe_cli validate
python -m pe_cli validate --json
python -m pe_cli validate --expected-topics 111
```

It checks catalog schema, IDs `1..111`, unique paths, file existence, allowed
metadata values, and presence of generated docs. It does **not** run the full
release gate; use `scripts/validate_release.py` before tagging. Exit code 1 on
blocking problems.

### `roles`

List curated role bundles or show one bundle's topics.

```bash
python -m pe_cli roles
python -m pe_cli roles --role ai
python -m pe_cli roles --role incident --json
```

Bundles: `backend`, `sre`, `platform`, `incident`, `security`, `ai`,
`database`, `performance`, `network`, `manager`. Bundles are starting points,
not reading assignments. Membership uses stable topic IDs only.

### `version`

```bash
python -m pe_cli version
python -m pe_cli version --json
```

The version is read from `SKILL.md`, so it cannot drift independently.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | success (including empty search results) |
| 1 | missing catalog, unknown topic/bundle, or validation failure |
| 2 | invalid command-line usage (argparse) |

## JSON Notes

- Catalog entries use exactly the fields in `docs/topic-catalog.json`.
- `show --json` includes `body` only when `--body` is passed.
- `validate --json` returns `status`, `topics`, `expected_topics`, `problems`,
  and `warnings`.
- Output is UTF-8 and does not depend on terminal width.
