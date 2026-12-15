"""Catalog integrity and drift tests (docs/topic-catalog.json/.md)."""

import json
import re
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


def test_reviewed_topics_metadata_is_well_formed(catalog):
    """REVIEWED_TOPICS must hold complete, well-shaped review records."""
    sys.path.insert(0, str(REPO / "scripts"))
    import generate_topic_catalog as gen

    assert gen.REVIEWED_TOPICS, "no reviewed topics recorded"
    for topic_id, review in gen.REVIEWED_TOPICS.items():
        assert 1 <= topic_id <= 111, f"reviewed topic id out of range: {topic_id}"
        assert review["review_status"] == "verified", topic_id
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", review["reviewed_at"]), topic_id
        sources = review["primary_sources"]
        assert sources, f"topic {topic_id}: verified with no primary_sources"
        for source in sources:
            assert set(source) == {"title", "url", "retrieved"}, source
            assert source["title"].strip(), source
            assert source["url"].startswith(("http://", "https://")), source
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", source["retrieved"]), source


def test_reviewed_topics_agree_with_the_catalog(catalog):
    """Every REVIEWED_TOPICS id must be a real topic in the catalog."""
    sys.path.insert(0, str(REPO / "scripts"))
    import generate_topic_catalog as gen

    catalog_ids = {entry["id"] for entry in catalog}
    assert set(gen.REVIEWED_TOPICS) <= catalog_ids
    # The reviewed set must be exactly the topics the catalog calls verified.
    verified_ids = {e["id"] for e in catalog if e["review_status"] == "verified"}
    assert set(gen.REVIEWED_TOPICS) == verified_ids


def test_every_verified_catalog_topic_has_sources(catalog):
    """A verified topic must carry a date and at least one usable source.

    Sources may be objects or plain strings (the catalog validator allows
    both), so this checks the shape that both satisfy.
    """
    for entry in catalog:
        if entry["review_status"] != "verified":
            continue
        assert entry["reviewed_at"], entry["id"]
        assert entry["primary_sources"], entry["id"]
        for source in entry["primary_sources"]:
            if isinstance(source, str):
                assert source.strip(), entry["id"]
                continue
            assert source["url"].startswith(("http://", "https://")), source
            assert source["retrieved"], source
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", source["retrieved"]), source


def test_reviewed_topics_reference_existing_topic_files(catalog):
    """Every REVIEWED_TOPICS id must point at a real topic file on disk.

    The catalog is generated from the same dict, so comparing ids to the
    catalog is circular. This checks the stronger property: the reviewed
    topic ids really are topic files with the expected frontmatter.
    """
    sys.path.insert(0, str(REPO / "scripts"))
    import generate_topic_catalog as gen

    by_id = {entry["id"]: entry for entry in catalog}
    for topic_id in gen.REVIEWED_TOPICS:
        entry = by_id[topic_id]
        path = REPO / entry["path"]
        assert path.is_file(), f"reviewed topic {topic_id} has no topic file"
        text = path.read_text(encoding="utf-8")
        assert f"topic: {topic_id}\n" in text
        assert f"title: {entry['title']}\n" in text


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
