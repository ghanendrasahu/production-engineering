"""Tests for the offline ``pe_cli`` package and its commands."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from pe_cli import __version__  # noqa: E402
from pe_cli.catalog import load_catalog, validate_catalog  # noqa: E402
from pe_cli.cli import main  # noqa: E402

REQUIRED_BUNDLES = {"backend", "sre", "platform", "incident", "security", "ai"}


def run(capsys, *argv: str) -> tuple[int, str, str]:
    code = main(list(argv))
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_list_all_topics_as_json(capsys):
    code, out, _ = run(capsys, "list", "--json")
    assert code == 0
    entries = json.loads(out)
    assert len(entries) == 111
    assert entries[0]["id"] == 1


def test_list_bundle_security(capsys):
    code, out, _ = run(capsys, "list", "--bundle", "security", "--json")
    assert code == 0
    entries = json.loads(out)
    assert len(entries) == 14
    assert {entry["id"] for entry in entries} == set(range(67, 81))


def test_search_keyword(capsys):
    code, out, _ = run(capsys, "search", "rate", "limit", "--json")
    assert code == 0
    entries = json.loads(out)
    assert entries
    assert entries[0]["id"] == 1


def test_search_no_match_is_success(capsys):
    code, out, _ = run(capsys, "search", "zzzz-no-such-topic")
    assert code == 0
    assert "no matching topics" in out


def test_show_topic_with_body(capsys):
    code, out, _ = run(capsys, "show", "14")
    assert code == 0
    assert "Idempotency" in out
    assert "## 1. Topic name and metadata" in out


def test_show_unknown_topic_is_an_error(capsys):
    code, _, err = run(capsys, "show", "999")
    assert code == 1
    assert "not found" in err


def test_show_json_metadata(capsys):
    code, out, _ = run(capsys, "show", "14", "--json", "--metadata-only")
    assert code == 0
    payload = json.loads(out)
    assert payload["id"] == 14
    assert "body" not in payload


def test_export_json_to_file(capsys, tmp_path):
    target = tmp_path / "catalog.json"
    code, _, err = run(capsys, "export", "--format", "json", "--output", str(target))
    assert code == 0
    assert "exported 111" in err
    entries = json.loads(target.read_text(encoding="utf-8"))
    assert len(entries) == 111


def test_export_markdown(capsys):
    code, out, _ = run(capsys, "export", "--format", "markdown", "--bundle", "ai")
    assert code == 0
    assert "# Topic Catalog Export" in out
    assert "Rate Limiting" in out


def test_export_csv(capsys):
    code, out, _ = run(capsys, "export", "--format", "csv", "--category", "J")
    assert code == 0
    rows = list(csv.DictReader(out.splitlines()))
    assert len(rows) == 3
    assert {row["id"] for row in rows} == {"109", "110", "111"}


def test_export_csv_handles_reviewed_topics_with_dict_sources(capsys):
    """Topics 1-8 carry primary_sources as {title, url, retrieved} objects.

    Exporting them must not crash and must render each source into a flat
    cell, so the CSV stays parseable.
    """
    code, out, err = run(capsys, "export", "--format", "csv", "--limit", "8")
    assert code == 0, err
    rows = list(csv.DictReader(out.splitlines()))
    assert len(rows) == 8
    reviewed = next(row for row in rows if row["id"] == "1")
    assert reviewed["review_status"] == "verified"
    assert reviewed["reviewed_at"]
    assert reviewed["primary_sources"]
    for cell in reviewed["primary_sources"].split(";"):
        assert cell.strip()
        assert "<http" in cell or cell.strip().startswith("http")


def test_export_csv_of_unreviewed_topic_has_empty_sources(capsys):
    code, out, err = run(capsys, "export", "--format", "csv", "--limit", "111")
    assert code == 0, err
    rows = list(csv.DictReader(out.splitlines()))
    assert len(rows) == 111
    unreviewed = next(row for row in rows if row["id"] == "9")
    assert unreviewed["review_status"] == "needs-review"
    assert unreviewed["primary_sources"] == ""


def test_roles_lists_required_bundles(capsys):
    code, out, _ = run(capsys, "roles", "--json")
    assert code == 0
    roles = json.loads(out)
    assert REQUIRED_BUNDLES <= {item["role"] for item in roles}
    assert all(item["topic_count"] > 0 for item in roles)


def test_roles_detail(capsys):
    code, out, _ = run(capsys, "roles", "--role", "incident", "--json")
    assert code == 0
    payload = json.loads(out)
    assert payload["role"] == "incident"
    assert {entry["id"] for entry in payload["topics"]} == {62, 63, 65, 109, 110, 111}


def test_unknown_bundle_is_an_error(capsys):
    code, _, err = run(capsys, "list", "--bundle", "not-a-role")
    assert code == 1
    assert "unknown role bundle" in err


def test_validate_command(capsys):
    code, out, _ = run(capsys, "validate", "--json")
    assert code == 0
    report = json.loads(out)
    assert report["status"] == "pass"
    assert report["topics"] == 111
    assert report["problems"] == []


def _catalog_entry() -> dict:
    entry = dict(load_catalog(REPO / "docs" / "topic-catalog.json")[0])
    return entry


def test_validate_catalog_accepts_the_real_catalog():
    entries = load_catalog(REPO / "docs" / "topic-catalog.json")
    assert validate_catalog(entries, repo=REPO) == []


def test_validate_catalog_rejects_malformed_primary_sources():
    """A malformed source entry must be reported, not crash the validator."""
    entry = _catalog_entry()

    entry["primary_sources"] = [123]
    problems = validate_catalog([entry], repo=REPO, expected_count=1)
    assert any("primary_sources entries must be strings" in p for p in problems)

    entry["primary_sources"] = ["   "]
    problems = validate_catalog([entry], repo=REPO, expected_count=1)
    assert any("primary_sources entries must be non-empty" in p for p in problems)

    entry["primary_sources"] = [{"title": "t"}]
    problems = validate_catalog([entry], repo=REPO, expected_count=1)
    assert any("non-empty string 'url'" in p for p in problems)
    assert any("non-empty string 'retrieved'" in p for p in problems)

    entry["primary_sources"] = [
        {"title": "t", "url": "ftp://example.com", "retrieved": "2026-12-14"}
    ]
    problems = validate_catalog([entry], repo=REPO, expected_count=1)
    assert any("url must be http(s)" in p for p in problems)

    entry["primary_sources"] = [
        {"title": "t", "url": "https://example.com", "retrieved": "14/12/2026"}
    ]
    problems = validate_catalog([entry], repo=REPO, expected_count=1)
    assert any("retrieved must be YYYY-MM-DD" in p for p in problems)


def test_validate_catalog_accepts_string_primary_sources():
    entry = _catalog_entry()
    entry["primary_sources"] = ["https://example.com/spec"]
    problems = validate_catalog([entry], repo=REPO, expected_count=1)
    assert not [p for p in problems if "primary_sources" in p], problems


def test_version_command(capsys):
    code, out, _ = run(capsys, "version")
    assert code == 0
    assert out.strip() == __version__


def test_module_entry_point_runs():
    result = subprocess.run(
        [sys.executable, "-m", "pe_cli", "version"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == __version__


def test_installed_console_script_name_is_declared():
    pyproject = (REPO / "pyproject.toml").read_text(encoding="utf-8")
    assert 'production-engineering = "pe_cli.cli:main"' in pyproject


@pytest.mark.parametrize("bundle", sorted(REQUIRED_BUNDLES))
def test_required_bundles_all_resolve_to_existing_topics(bundle):
    from pe_cli.bundles import get_bundle
    from pe_cli.catalog import load_catalog

    entries = load_catalog()
    ids = {entry["id"] for entry in entries}
    assert set(get_bundle(bundle)["topics"]) <= ids
