#!/usr/bin/env python3
"""Generate (or verify) docs/topic-index.md from the topic files and the registry.

Usage:
    python scripts/generate_topic_index.py           # write docs/topic-index.md
    python scripts/generate_topic_index.py --check   # fail if docs/topic-index.md is out of date

Topic numbers, titles and categories come from scripts/topic_registry.py;
filenames come from the topics directory, so a renamed slug is picked up here.
"""

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import topic_registry as registry  # noqa: E402

TOP = REPO / ".agents" / "skills" / "production-engineering" / "topics"
DOC = REPO / "docs" / "topic-index.md"

NAMES = registry.all_topics()
CATEGORY_NAMES = registry.CATEGORY_NAMES
category_of = registry.category_of


def topic_files() -> dict[int, str]:
    mapping = {}
    for path in TOP.glob("[0-9][0-9][0-9]-*.md"):
        m = re.match(r"(\d{3})-(.+)\.md$", path.name)
        if m:
            mapping[int(m.group(1))] = path.name
    return mapping


def render() -> str:
    files = topic_files()
    total = registry.total()
    missing = [n for n in range(1, total + 1) if n not in files]
    if missing:
        raise SystemExit(f"missing topic files: {missing}")
    rows = [
        f"| {n} | [{NAMES[n]}](../.agents/skills/production-engineering/topics/{files[n]}) | {category_of(n)} |"
        for n in range(1, total + 1)
    ]
    by_cat: dict[str, list[int]] = {}
    for n in range(1, total + 1):
        by_cat.setdefault(category_of(n), []).append(n)
    out = [
        "# Topic Index",
        "",
        f"All {total} topics, numbered 1–{total}, grouped by category. Topic IDs are stable forever — docs are never renumbered. "
        f"Topics 1–{registry.CANONICAL_COUNT} are the frozen original scope; {registry.CANONICAL_COUNT + 1}+ are accepted proposals.",
        "",
        "| # | Topic (path) | Category |",
        "|---|---|---|",
        *rows,
        "",
        "## By Category",
        "",
    ]
    for cat in registry.CATEGORY_ORDER:
        if cat not in by_cat:
            continue
        names = ", ".join(f"{n} {NAMES[n]}" for n in by_cat[cat])
        out.append(
            f"### Category {cat} — {CATEGORY_NAMES[cat]} ({len(by_cat[cat])} topics)\n\n{names}\n"
        )
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check", action="store_true", help="fail if the doc is out of date"
    )
    args = parser.parse_args()
    content = render()
    if args.check:
        if not DOC.exists() or DOC.read_text(encoding="utf-8") != content:
            print(
                "docs/topic-index.md is out of date — run: python scripts/generate_topic_index.py"
            )
            return 1
        print("docs/topic-index.md is up to date")
        return 0
    DOC.write_text(content, encoding="utf-8")
    print(f"wrote {DOC}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
