"""Topic coverage tests: registry numbering, uniqueness, and canonical titles."""

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import topic_registry as registry  # noqa: E402

TOPICS = REPO / ".agents" / "skills" / "production-engineering" / "topics"


def _topics():
    return list(TOPICS.glob("[0-9][0-9][0-9]-*.md"))


def test_topic_count_matches_registry():
    assert len(_topics()) == registry.total()


def test_numbering_is_contiguous_and_unique():
    nums = sorted(int(re.match(r"(\d+)-", f.name).group(1)) for f in _topics())
    assert nums == list(range(1, registry.total() + 1))


def test_slugs_are_unique():
    slugs = [f.name.split("-", 1)[1] for f in _topics()]
    assert len(slugs) == len(set(slugs))


def test_registry_titles_match_all_topics():
    for f in _topics():
        n = int(re.match(r"(\d+)-", f.name).group(1))
        m = re.search(r"(?m)^title:\s*(.+)$", f.read_text(encoding="utf-8"))
        assert m, f"no title in {f.name}"
        assert m.group(1).strip() == registry.all_topics()[n]


def test_canonical_scope_and_category_totals_remain_frozen():
    assert registry.CANONICAL == {
        **{n: registry.CANONICAL[n] for n in range(1, 112)}
    }
    totals = registry.category_totals()
    for category, expected in registry.CANONICAL_CATEGORY_TOTALS.items():
        assert totals[category] == expected
