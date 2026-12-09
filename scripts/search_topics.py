#!/usr/bin/env python3
"""Search the topic catalog offline.

Examples:
    python scripts/search_topics.py "rate limit"
    python scripts/search_topics.py --role sre --category C
    python scripts/search_topics.py idempotency --json

The catalog is plain JSON, so this works with no network access and no
third-party packages.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "docs" / "topic-catalog.json"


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


def tokens(text: str) -> set[str]:
    result = set()
    for token in re.findall(r"[a-z0-9+.]+", text.lower()):
        if len(token) < 3 or token in STOPWORDS:
            continue
        if len(token) > 4 and token.endswith("s"):
            token = token[:-1]
        result.add(token)
    return result


def score(entry: dict, query_tokens: set[str]) -> int:
    title = tokens(entry["title"])
    summary = tokens(entry["summary"])
    roles = tokens(" ".join(entry["roles"]))
    return (
        4 * len(query_tokens & title)
        + 2 * len(query_tokens & summary)
        + len(query_tokens & roles)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Search docs/topic-catalog.json")
    parser.add_argument("query", nargs="*", help="keywords (all optional)")
    parser.add_argument("--role", help="filter by exact role, e.g. sre")
    parser.add_argument("--category", help="filter by category letter, e.g. D")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    if not CATALOG.exists():
        print(
            "docs/topic-catalog.json is missing — run: "
            "python scripts/generate_topic_catalog.py",
            file=sys.stderr,
        )
        return 1

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    query_tokens = tokens(" ".join(args.query))

    results = []
    for entry in catalog:
        if args.role and args.role not in entry["roles"]:
            continue
        if args.category and entry["category"] != args.category.upper():
            continue
        value = score(entry, query_tokens) if query_tokens else 0
        if query_tokens and value == 0:
            continue
        results.append((value, entry))

    results.sort(key=lambda item: (-item[0], item[1]["id"]))
    results = results[: args.limit]

    if args.json:
        print(
            json.dumps(
                [entry for _, entry in results], indent=2, ensure_ascii=False
            )
        )
        return 0

    if not results:
        print("no matching topics")
        return 0

    for _, entry in results:
        print(
            f"{entry['id']:3d}  {entry['title']:<38} "
            f"{entry['category']}  {'/'.join(entry['roles'])}"
        )
        print(f"     {entry['path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
