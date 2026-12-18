#!/usr/bin/env python3
"""Check the topic library: contiguous numbering, unique files, frozen original scope.

Verifies:
- exactly one file per topic number, zero gaps, zero duplicates
- filename number matches frontmatter topic field
- titles match the registry (canonical 1-111 frozen, extension 112+ append-only)
- canonical category totals A=24 B=26 C=16 D=14 E=2 F=6 G=6 H=9 I=5 J=3 unchanged
- every extension topic (112+) has a proposal record under docs/proposals/
"""

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import topic_registry as registry  # noqa: E402

TOPICS = REPO / ".agents" / "skills" / "production-engineering" / "topics"
PROPOSALS = REPO / "docs" / "proposals"

CANONICAL = registry.CANONICAL
EXPECTED = registry.all_topics()
TOTAL = registry.total()


def main() -> int:
    problems: list[str] = []

    files = list(TOPICS.glob("[0-9][0-9][0-9]-*.md"))
    nums: list[int] = []
    titles: dict[int, str] = {}
    for f in files:
        m = re.match(r"(\d{3})-([a-z0-9-]+)\.md", f.name)
        if not m:
            problems.append(f"bad filename: {f.name}")
            continue
        n = int(m.group(1))
        nums.append(n)
        text = f.read_text(encoding="utf-8")
        tm = re.search(r"(?m)^title:\s*(.+)$", text)
        titles[n] = tm.group(1).strip() if tm else None
        fm_num = re.search(r"(?m)^topic:\s*(\d+)\s*$", text)
        if not fm_num or int(fm_num.group(1)) != n:
            problems.append(f"{f.name}: frontmatter topic field != filename number")
        cat_m = re.search(r"(?m)^category:\s*(\S+)\s*$", text)
        if not cat_m or cat_m.group(1) != registry.category_of(n):
            problems.append(f"{f.name}: frontmatter category != registry category")

    missing = [n for n in range(1, TOTAL + 1) if n not in nums]
    unexpected = sorted(n for n in nums if n not in EXPECTED)
    duplicates = sorted({n for n in nums if nums.count(n) > 1})
    wrong = {n: t for n, t in titles.items() if t != EXPECTED.get(n)}

    cat_counts = registry.category_totals()

    problems += [f"missing topic number(s): {missing}"] if missing else []
    problems += [f"topic number(s) not in registry: {unexpected}"] if unexpected else []
    problems += [f"duplicate topic number(s): {duplicates}"] if duplicates else []
    problems += [
        f"title mismatch topic {n}: {t!r} != {EXPECTED[n]!r}" for n, t in wrong.items()
    ]

    for cat, expected in registry.CANONICAL_CATEGORY_TOTALS.items():
        got = cat_counts.get(cat, 0)
        if got != expected:
            problems.append(
                f"original scope changed — category {cat}: expected {expected} topics, found {got}"
            )

    for cat in sorted(set(cat_counts) - set(registry.CANONICAL_CATEGORY_TOTALS)):
        print(f"extension category {cat}: {cat_counts[cat]} topics")

    if len(files) != TOTAL:
        problems.append(f"expected {TOTAL} topic files, found {len(files)}")

    # Extension topics are proposal-gated; the record must exist before the doc does.
    if registry.EXTENSION:
        if not PROPOSALS.is_dir():
            problems.append("extension topics present but docs/proposals/ is missing")
        else:
            records = " ".join(
                p.read_text(encoding="utf-8") for p in PROPOSALS.glob("*.md")
            )
            uncovered = [
                n
                for n in registry.EXTENSION
                if not re.search(rf"(?<!\d){n}(?!\d)", records)
            ]
            if uncovered:
                problems.append(
                    f"no docs/proposals/ record naming extension topic(s): {uncovered}"
                )

    print(f"topics checked: {len(files)} (expected {TOTAL}) | problems: {len(problems)}")
    for p in problems:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
