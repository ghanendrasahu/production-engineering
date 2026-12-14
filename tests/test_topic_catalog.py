"""Catalog integrity and drift tests (docs/topic-catalog.json/.md)."""

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "docs" / "topic-catalog.json"
CATALOG_MD = REPO / "docs" / "topic-catalog.md"
TOPICS = REPO / ".agents" / "skills" / "production-engineering" / "topics"

REQUIRED_FIELDS = {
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
}
VALID_ROLES = {
    "backend-engineer",
    "database-engineer",
    "devops-engineer",
    "engineering-manager",
    "incident-commander",
    "network-engineer",
    "performance-engineer",
    "platform-engineer",
    "security-engineer",
    "software-engineer",
    "sre",
}


@pytest.fixture(scope="module")
def catalog():
    assert CATALOG.exists(), "docs/topic-catalog.json is missing"
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def test_catalog_has_111_entries(catalog):
    assert len(catalog) == 111


def test_catalog_ids_and_paths_cover_every_topic(catalog):
    ids = [entry["id"] for entry in catalog]
    assert ids == list(range(1, 112))

    paths = [entry["path"] for entry in catalog]
    assert len(paths) == len(set(paths))
    for entry in catalog:
        path = REPO / entry["path"]
        assert path.is_file(), f"catalog path does not exist: {entry['path']}"
        assert path.parent == TOPICS
        assert path.name.startswith(f"{entry['id']:03d}-")
        assert int(path.name[:3]) == entry["id"]


def test_catalog_entries_have_exact_required_fields(catalog):
    for entry in catalog:
        assert set(entry) == REQUIRED_FIELDS, (
            f"topic {entry.get('id')}: unexpected fields {set(entry) ^ REQUIRED_FIELDS}"
        )


def test_catalog_review_metadata_matches_policy(catalog):
    sys.path.insert(0, str(REPO / "scripts"))
    import generate_topic_catalog as gen

    for entry in catalog:
        assert entry["difficulty"] == "intermediate"
        assert entry["maturity"] == "stable"
        review = gen.REVIEWED_TOPICS.get(entry["id"])
        if review is None:
            assert entry["review_status"] == "needs-review"
            assert entry["reviewed_at"] is None
            assert entry["primary_sources"] == []
        else:
            assert entry["review_status"] == review["review_status"]
            assert entry["reviewed_at"] == review["reviewed_at"]
            assert entry["primary_sources"] == review["primary_sources"]


def test_catalog_titles_categories_and_summaries(catalog):
    for entry in catalog:
        text = (REPO / entry["path"]).read_text(encoding="utf-8")
        assert f"topic: {entry['id']}\n" in text
        assert f"title: {entry['title']}\n" in text
        assert f"category: {entry['category']}\n" in text
        assert entry["summary"], f"topic {entry['id']}: empty summary"
        assert len(entry["summary"]) <= 1000, f"topic {entry['id']}: summary too long"


def test_catalog_roles_are_known_and_non_empty(catalog):
    for entry in catalog:
        assert entry["roles"], f"topic {entry['id']}: no roles"
        assert set(entry["roles"]) <= VALID_ROLES, (
            f"topic {entry['id']}: unknown roles {set(entry['roles']) - VALID_ROLES}"
        )


def test_catalog_docs_exist_and_link_to_source():
    assert CATALOG_MD.exists()
    text = CATALOG_MD.read_text(encoding="utf-8")
    assert "topic-catalog.json" in text
    assert "needs-review" in text
    assert "111" in text


def test_catalog_is_not_stale():
    """Regenerate in-memory and compare — the same check CI runs."""
    sys.path.insert(0, str(REPO / "scripts"))
    import generate_topic_catalog as gen

    catalog = gen.build_catalog()
    assert CATALOG.read_text(encoding="utf-8") == gen.render_json(catalog), (
        "docs/topic-catalog.json is stale — run: python scripts/generate_topic_catalog.py"
    )
    assert CATALOG_MD.read_text(encoding="utf-8") == gen.render_markdown(catalog), (
        "docs/topic-catalog.md is stale — run: python scripts/generate_topic_catalog.py"
    )
