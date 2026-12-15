"""Catalog loading, validation, and offline search.

This is the single implementation used by the CLI, the legacy
``scripts/search_topics.py`` wrapper, and the test suite.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable

REPO = Path(__file__).resolve().parent.parent
DEFAULT_CATALOG = REPO / "docs" / "topic-catalog.json"

REQUIRED_FIELDS = (
    "id",
    "title",
    "category",
    "path",
    "difficulty",
    "maturity",
    "roles",
    "primary_sources",
    "reviewed_at",
    "review_status",
    "summary",
)

ALLOWED_DIFFICULTY = {"beginner", "intermediate", "advanced"}
ALLOWED_MATURITY = {"experimental", "stable", "deprecated"}
ALLOWED_REVIEW_STATUS = {"verified", "needs-review", "unreviewed"}
SUPPORTED_TOPIC_COUNT = 111

STOPWORDS = {
    "the",
    "a",
    "an",
    "of",
    "and",
    "or",
    "for",
    "in",
    "on",
    "to",
    "with",
    "by",
    "is",
    "are",
    "be",
    "this",
    "that",
    "it",
    "as",
    "at",
    "from",
    "no",
    "not",
    "such",
    "topic",
    "topics",
}

_TOKEN = re.compile(r"[a-z0-9+.]+")


class CatalogError(RuntimeError):
    """Raised when the catalog cannot be loaded or is structurally invalid."""


def load_catalog(path: str | Path | None = None) -> list[dict[str, Any]]:
    catalog_path = Path(path) if path is not None else DEFAULT_CATALOG
    if not catalog_path.is_absolute():
        catalog_path = REPO / catalog_path
    if not catalog_path.exists():
        raise CatalogError(
            f"catalog not found: {catalog_path} — run "
            "python scripts/generate_topic_catalog.py"
        )
    try:
        data = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CatalogError(f"cannot read catalog {catalog_path}: {exc}") from exc
    if not isinstance(data, list):
        raise CatalogError(f"catalog {catalog_path} must be a JSON list")
    return data


def tokens(text: str) -> set[str]:
    result: set[str] = set()
    for token in _TOKEN.findall(text.lower()):
        if len(token) < 3 or token in STOPWORDS:
            continue
        if len(token) > 4 and token.endswith("s"):
            token = token[:-1]
        result.add(token)
    return result


def score(entry: dict[str, Any], query_tokens: set[str]) -> int:
    title = tokens(str(entry.get("title", "")))
    summary = tokens(str(entry.get("summary", "")))
    roles = tokens(" ".join(str(role) for role in entry.get("roles", [])))
    return (
        4 * len(query_tokens & title)
        + 2 * len(query_tokens & summary)
        + len(query_tokens & roles)
    )


def search(
    entries: Iterable[dict[str, Any]],
    query: str = "",
    *,
    role: str | None = None,
    category: str | None = None,
    ids: set[int] | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Return matching catalog entries, best match first.

    ``limit <= 0`` means "no limit". Unknown roles/categories simply match
    nothing rather than raising — the CLI reports the empty result.
    """

    query_tokens = tokens(query)
    wanted_category = category.upper() if category else None
    results: list[tuple[int, dict[str, Any]]] = []
    for entry in entries:
        if ids is not None and entry.get("id") not in ids:
            continue
        if role and role not in entry.get("roles", []):
            continue
        if wanted_category and entry.get("category") != wanted_category:
            continue
        value = score(entry, query_tokens) if query_tokens else 0
        if query_tokens and value == 0:
            continue
        results.append((value, entry))
    results.sort(key=lambda item: (-item[0], item[1].get("id", 0)))
    if limit > 0:
        results = results[:limit]
    return [entry for _, entry in results]


def find_by_id(
    entries: Iterable[dict[str, Any]], topic_id: int
) -> dict[str, Any] | None:
    for entry in entries:
        if entry.get("id") == topic_id:
            return entry
    return None


def _is_iso_date(value: str) -> bool:
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value))


def validate_catalog(
    entries: list[dict[str, Any]],
    *,
    repo: Path = REPO,
    expected_count: int = SUPPORTED_TOPIC_COUNT,
) -> list[str]:
    """Return a list of blocking catalog problems (empty means valid)."""

    problems: list[str] = []
    if len(entries) != expected_count:
        problems.append(
            f"catalog has {len(entries)} entries; expected {expected_count}"
        )

    seen_ids: set[int] = set()
    seen_paths: set[str] = set()
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            problems.append(f"entry {index} is not an object")
            continue
        missing = [field for field in REQUIRED_FIELDS if field not in entry]
        if missing:
            problems.append(f"entry {index} missing fields: {', '.join(missing)}")
            continue

        topic_id = entry["id"]
        if not isinstance(topic_id, int) or isinstance(topic_id, bool):
            problems.append(f"entry {index} id is not an integer")
        elif topic_id in seen_ids:
            problems.append(f"duplicate topic id: {topic_id}")
        else:
            seen_ids.add(topic_id)

        if entry["category"] not in set("ABCDEFGHIJ"):
            problems.append(f"topic {topic_id}: invalid category {entry['category']!r}")
        if entry["difficulty"] not in ALLOWED_DIFFICULTY:
            problems.append(
                f"topic {topic_id}: invalid difficulty {entry['difficulty']!r}"
            )
        if entry["maturity"] not in ALLOWED_MATURITY:
            problems.append(f"topic {topic_id}: invalid maturity {entry['maturity']!r}")
        if entry["review_status"] not in ALLOWED_REVIEW_STATUS:
            problems.append(
                f"topic {topic_id}: invalid review_status {entry['review_status']!r}"
            )
        if entry["reviewed_at"] is not None and not (
            isinstance(entry["reviewed_at"], str) and _is_iso_date(entry["reviewed_at"])
        ):
            problems.append(f"topic {topic_id}: reviewed_at must be null or YYYY-MM-DD")
        if not isinstance(entry["roles"], list) or not all(
            isinstance(role, str) and role for role in entry["roles"]
        ):
            problems.append(f"topic {topic_id}: roles must be a list of strings")
        if not isinstance(entry["primary_sources"], list):
            problems.append(f"topic {topic_id}: primary_sources must be a list")
        else:
            for source in entry["primary_sources"]:
                if isinstance(source, str):
                    if not source.strip():
                        problems.append(
                            f"topic {topic_id}: primary_sources entries must be non-empty"
                        )
                    continue
                if not isinstance(source, dict):
                    problems.append(
                        f"topic {topic_id}: primary_sources entries must be strings "
                        f"or {title, url, retrieved} objects"
                    )
                    continue
                for key in ("title", "url", "retrieved"):
                    value = source.get(key)
                    if not isinstance(value, str) or not value.strip():
                        problems.append(
                            f"topic {topic_id}: primary_sources entry needs a "
                            f"non-empty string {key!r}"
                        )
                url = source.get("url")
                if isinstance(url, str) and url.strip():
                    if not url.startswith(("http://", "https://")):
                        problems.append(
                            f"topic {topic_id}: primary_sources url must be http(s): {url!r}"
                        )
                retrieved = source.get("retrieved")
                if isinstance(retrieved, str) and retrieved.strip():
                    if not _is_iso_date(retrieved.strip()):
                        problems.append(
                            f"topic {topic_id}: primary_sources retrieved must be YYYY-MM-DD"
                        )
        if not isinstance(entry["summary"], str) or not entry["summary"].strip():
            problems.append(f"topic {topic_id}: summary must be non-empty")

        path_value = entry["path"]
        if not isinstance(path_value, str) or not path_value:
            problems.append(f"topic {topic_id}: path must be a non-empty string")
            continue
        if Path(path_value).is_absolute() or path_value.startswith(".."):
            problems.append(f"topic {topic_id}: path must be repository-relative")
            continue
        if path_value in seen_paths:
            problems.append(f"duplicate topic path: {path_value}")
            continue
        seen_paths.add(path_value)
        if not (repo / path_value).is_file():
            problems.append(f"topic {topic_id}: file does not exist: {path_value}")

    expected_ids = set(range(1, expected_count + 1))
    if seen_ids != expected_ids:
        missing_ids = sorted(expected_ids - seen_ids)
        extra_ids = sorted(seen_ids - expected_ids)
        if missing_ids:
            problems.append(f"missing topic ids: {missing_ids}")
        if extra_ids:
            problems.append(f"unexpected topic ids: {extra_ids}")
    return problems
