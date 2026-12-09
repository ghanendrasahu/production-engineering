"""External-link checker tests — parsing, scope, and offline reporting."""

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import check_external_links as links  # noqa: E402


SAMPLE = """# 001 — Sample

## 23. Troubleshooting guide

- https://narrative.example.com/should-not-be-checked

## 24. Further reading and authoritative references

- https://docs.python.org/3/
- https://example.com/fake
- https://localhost/health
- https://service.invalid/spec
- https://docs.python.org/3/ (duplicate)

**Related topics in this library:** `#2 Caching`
"""


def test_extract_only_section_24():
    found, skipped = links.extract_links(SAMPLE)
    assert found == ["https://docs.python.org/3/"]
    assert "https://narrative.example.com/should-not-be-checked" not in found


def test_example_and_local_hosts_are_skipped():
    _, skipped = links.extract_links(SAMPLE)
    assert "https://example.com/fake" in skipped
    assert "https://localhost/health" in skipped
    assert "https://service.invalid/spec" in skipped


def test_duplicates_removed_and_trailing_punctuation_stripped():
    text = (
        "## 24. Further reading and authoritative references\n\n"
        "See https://docs.python.org/3/reference/.\n"
        "Also https://docs.python.org/3/reference/.\n"
    )
    found, _ = links.extract_links(text)
    assert found == ["https://docs.python.org/3/reference/"]


def test_all_topics_scanned_and_examples_excluded():
    data = links.collect()
    assert len(data["topics"]) == 111
    assert len(data["links"]) > 100
    for url in data["links"]:
        assert url.startswith(("http://", "https://"))
        host = url.split("/")[2].lower()
        assert not links.ignored_host(host), f"example host leaked: {url}"
    for url in data["skipped"]:
        host = url.split("/")[2].lower()
        assert links.ignored_host(host)


def test_offline_cli_writes_json_and_markdown(tmp_path, monkeypatch):
    report_json = tmp_path / "links.json"
    report_md = tmp_path / "links.md"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "check_external_links.py",
            "--offline",
            "--json",
            str(report_json),
            "--markdown",
            str(report_md),
        ],
    )
    assert links.main() == 0
    report = json.loads(report_json.read_text(encoding="utf-8"))
    assert report["offline"] is True
    assert report["scope"] == "section-24 further-reading"
    assert report["summary"]["topics"] == 111
    assert all(item["outcome"] == "unchecked" for item in report["results"])
    assert "warn-only" in report_md.read_text(encoding="utf-8")


def test_ignored_host_rules():
    assert links.ignored_host("example.com")
    assert links.ignored_host("api.example.com")
    assert links.ignored_host("docs.example.org")
    assert links.ignored_host("127.0.0.1")
    assert links.ignored_host("printer.local")
    assert not links.ignored_host("docs.python.org")
