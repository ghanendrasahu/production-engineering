"""Tests for the release validator, bundle builder, and release notes."""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import build_release_bundle as bundle  # noqa: E402
import release_notes  # noqa: E402
import validate_release  # noqa: E402


def test_current_tree_passes_release_validation(tmp_path):
    output = tmp_path / "release.json"
    markdown = tmp_path / "release.md"
    code = validate_release.main(["--output", str(output), "--markdown", str(markdown)])
    assert code == 0
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["status"] == "pass"
    assert report["blocking"] == []
    assert report["version"]
    assert markdown.is_file()
    assert "Release validation" in markdown.read_text(encoding="utf-8")


def test_version_mismatch_is_blocking(tmp_path):
    output = tmp_path / "release.json"
    code = validate_release.main(["--version", "9.9.9", "--output", str(output)])
    assert code == 1
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["status"] == "fail"
    assert any("version" in item.lower() for item in report["blocking"])


def test_secret_scanner_detects_credential_pattern(tmp_path):
    secret = tmp_path / "leak.md"
    secret.write_text("token: ghp_" + "a" * 32 + "\n", encoding="utf-8")
    findings = validate_release.scan_secrets([secret])
    assert findings and "credential-like" in findings[0]


def test_absolute_path_scanner_detects_home_directory(tmp_path):
    leak = tmp_path / "path.md"
    leak.write_text("see /home/dev/private/file\n", encoding="utf-8")
    findings = validate_release.scan_absolute_paths([leak])
    assert findings and "machine-local" in findings[0]


def test_manifest_validation_accepts_built_bundle(tmp_path):
    result = bundle.build_bundle(
        version=validate_release.discover_version(),
        output_dir=tmp_path,
        timestamp="2026-12-09T00:00:00Z",
    )
    code = validate_release.main(
        [
            "--manifest",
            result["manifest"],
            "--output",
            str(tmp_path / "report.json"),
        ]
    )
    assert code == 0


def test_manifest_validation_rejects_bad_hash(tmp_path):
    manifest = tmp_path / "release-manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "release_version": validate_release.discover_version(),
                "source_commit_sha": "0" * 40,
                "build_timestamp": "2026-12-09T00:00:00Z",
                "repository_url": "https://github.com/ghanendrasahu/production-engineering",
                "topic_count": 111,
                "artifact_sha256": "not-a-hash",
                "artifact_sha256_scope": "test",
                "validation_status": "pass",
            }
        ),
        encoding="utf-8",
    )
    code = validate_release.main(
        ["--manifest", str(manifest), "--output", str(tmp_path / "report.json")]
    )
    assert code == 1


def test_bundle_is_filtered_deterministic_and_manifested(tmp_path):
    version = validate_release.discover_version()
    first = bundle.build_bundle(
        version=version,
        output_dir=tmp_path / "one",
        timestamp="2026-12-09T00:00:00Z",
    )
    second = bundle.build_bundle(
        version=version,
        output_dir=tmp_path / "two",
        timestamp="2026-12-09T00:00:00Z",
    )
    assert first["artifact_sha256"] == second["artifact_sha256"]
    assert first["artifact_sha256"] == second["artifact_sha256"]

    zip_path = Path(first["artifact"])
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        assert (
            f"production-engineering-v{version}/.agents/skills/production-engineering/SKILL.md"
            in names
        )
        assert f"production-engineering-v{version}/docs/topic-catalog.json" in names
        assert f"production-engineering-v{version}/release-manifest.json" in names
        assert not any("/tests/" in name for name in names)
        assert not any("/.venv/" in name for name in names)
        assert not any(name.endswith("example.db") for name in names)
        manifest = json.loads(
            archive.read(f"production-engineering-v{version}/release-manifest.json")
        )
    assert manifest["release_version"] == version
    assert manifest["topic_count"] == 111
    assert len(manifest["source_commit_sha"]) == 40
    assert len(manifest["artifact_sha256"]) == 64
    assert "excluding release-manifest.json" in manifest["artifact_sha256_scope"]

    sidecar = json.loads(Path(first["manifest"]).read_text(encoding="utf-8"))
    actual = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    assert sidecar["artifact_sha256"] == actual
    assert sidecar["bundle_payload_sha256"] == manifest["artifact_sha256"]


def test_bundle_rejects_wrong_topic_count(tmp_path):
    with pytest.raises(ValueError, match="expected 999"):
        bundle.build_bundle(
            version=validate_release.discover_version(),
            output_dir=tmp_path,
            expected_topics=999,
        )


def test_include_rules_exclude_sensitive_and_local_files():
    assert bundle.is_included(".agents/skills/production-engineering/SKILL.md")
    assert bundle.is_included("docs/usage.md")
    assert bundle.is_included(".github/workflows/release.yml")
    assert not bundle.is_included("tests/test_cli.py")
    assert not bundle.is_included(".venv/lib/python3.14/site-packages/x.py")
    assert not bundle.is_included("examples/fastapi/.env")
    assert not bundle.is_included("example.db")
    assert not bundle.is_included("keys/server.pem")


def test_release_notes_include_changelog_verification_and_upgrade():
    version = validate_release.discover_version()
    notes = release_notes.render(version)
    assert notes.startswith(f"# v{version}")
    assert "## Verify the release" in notes
    assert "gh attestation verify" in notes
    assert "## Upgrade from v2.0.0" in notes or "## Upgrade" in notes
    assert "Known limitations" in notes
    assert "release-manifest.json" in notes


def test_release_notes_reject_missing_version():
    with pytest.raises(ValueError):
        release_notes.extract_section("0.0.1")


def test_review_status_note_matches_the_catalog():
    """The known-limitations line must be derived from the catalog."""
    catalog = json.loads(
        (REPO / "docs" / "topic-catalog.json").read_text(encoding="utf-8")
    )
    verified = sum(1 for e in catalog if e["review_status"] == "verified")
    note = release_notes._review_status_note()
    # The wording must stay "N of M topics" in every branch, including the
    # all-verified one, so this contract does not break once the catalog is
    # fully reviewed.
    assert f"{verified} of {len(catalog)} topics" in note
    assert "as of this build" in note
    if verified:
        assert "No human external reviewer has countersigned" in note


def test_review_status_note_survives_a_broken_catalog(tmp_path, monkeypatch):
    """A missing or non-list catalog must not crash the release notes."""
    monkeypatch.setattr(release_notes, "REPO", tmp_path)
    (tmp_path / "docs").mkdir()
    note = release_notes._review_status_note()
    assert "could not be read" in note

    (tmp_path / "docs" / "topic-catalog.json").write_text("{not json", encoding="utf-8")
    assert "could not be read" in release_notes._review_status_note()

    (tmp_path / "docs" / "topic-catalog.json").write_text(
        json.dumps({"not": "a list"}), encoding="utf-8"
    )
    assert "not a JSON list" in release_notes._review_status_note()


def test_release_notes_do_not_contradict_the_changelog_section():
    """The derived review note must not restate the catalog as of an old release.

    The CHANGELOG section for a released version describes that release's
    state. The known-limitations line describes the catalog as of this build.
    Both appear in the generated notes, so they must not make contradictory
    claims about the same topics.
    """
    notes = release_notes.render("2.1.0")
    assert "as of this build" in notes
    # The historical section keeps its original wording but is scoped to the
    # release it belongs to.
    assert "describe the state **at the 2.1.0 release**" in notes


def test_source_verification_doc_counts_must_match_the_catalog():
    """The counts table is checked by the release gate, so it must agree."""
    check = validate_release.check_review_status_doc()
    assert check.problems == [], check.problems


def test_source_verification_doc_check_detects_stale_counts(tmp_path):
    """A drifted counts table must be reported, not silently accepted."""
    repo = tmp_path
    (repo / "docs").mkdir()
    (repo / "docs" / "topic-catalog.json").write_text(
        json.dumps(
            [
                {
                    "id": 1,
                    "review_status": "verified",
                    "reviewed_at": "2026-12-14",
                    "primary_sources": [
                        {"title": "t", "url": "https://e", "retrieved": "2026-12-14"}
                    ],
                },
                {
                    "id": 2,
                    "review_status": "needs-review",
                    "reviewed_at": None,
                    "primary_sources": [],
                },
            ]
        ),
        encoding="utf-8",
    )
    (repo / "docs" / "source-verification.md").write_text(
        "## Current Counts\n\n"
        "| `review_status: verified` | 99 |\n"
        "| `review_status: needs-review` | 0 |\n"
        "| `review_status: unreviewed` | 0 |\n"
        "| `reviewed_at` non-null | 99 |\n"
        "| `primary_sources` non-empty | 99 |\n",
        encoding="utf-8",
    )
    check = validate_release.check_review_status_doc(repo)
    assert check.problems
    assert any("verified count says 99" in p for p in check.problems)


def _write_review_doc(repo, body: str, counts: str) -> None:
    (repo / "docs").mkdir(exist_ok=True)
    (repo / "docs" / "topic-catalog.json").write_text(counts, encoding="utf-8")
    (repo / "docs" / "source-verification.md").write_text(body, encoding="utf-8")


TWO_TOPIC_CATALOG = json.dumps(
    [
        {
            "id": 1,
            "review_status": "verified",
            "reviewed_at": "2026-12-14",
            "primary_sources": [
                {"title": "t", "url": "https://e", "retrieved": "2026-12-14"}
            ],
        },
        {
            "id": 2,
            "review_status": "needs-review",
            "reviewed_at": None,
            "primary_sources": [],
        },
    ]
)


def test_source_verification_doc_check_requires_the_counts_section(tmp_path):
    """A page without the counts table must fail, not silently pass."""
    _write_review_doc(
        tmp_path,
        "# Source Verification\n\nNo table here.\n",
        TWO_TOPIC_CATALOG,
    )
    check = validate_release.check_review_status_doc(tmp_path)
    assert check.problems
    assert any("Current Counts" in p for p in check.problems)


def test_source_verification_doc_check_rejects_duplicate_rows(tmp_path):
    """A duplicated count row must be reported, not resolved last-wins."""
    _write_review_doc(
        tmp_path,
        "## Current Counts\n\n"
        "| `review_status: verified` | 1 |\n"
        "| `review_status: verified` | 99 |\n"
        "| `review_status: needs-review` | 1 |\n"
        "| `review_status: unreviewed` | 0 |\n"
        "| `reviewed_at` non-null | 1 |\n"
        "| `primary_sources` non-empty | 1 |\n",
        TWO_TOPIC_CATALOG,
    )
    check = validate_release.check_review_status_doc(tmp_path)
    assert check.problems
    assert any("duplicate count row" in p for p in check.problems)


def test_source_verification_doc_check_ignores_other_tables(tmp_path):
    """A same-looking row in another section must not supply a count."""
    _write_review_doc(
        tmp_path,
        "## Current Counts\n\n"
        "| `review_status: verified` | 1 |\n"
        "| `review_status: needs-review` | 1 |\n"
        "| `review_status: unreviewed` | 0 |\n"
        "| `reviewed_at` non-null | 1 |\n"
        "| `primary_sources` non-empty | 1 |\n"
        "\n## Something Else\n\n"
        "| `review_status: verified` | 99 |\n",
        TWO_TOPIC_CATALOG,
    )
    check = validate_release.check_review_status_doc(tmp_path)
    assert check.problems == [], check.problems


def test_review_status_note_handles_all_verified(tmp_path, monkeypatch):
    """When every topic is reviewed there is nothing left pending."""
    monkeypatch.setattr(release_notes, "REPO", tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "topic-catalog.json").write_text(
        json.dumps([{"review_status": "verified"}]), encoding="utf-8"
    )
    note = release_notes._review_status_note()
    # Must stay "N of M topics" so the existing contract test does not
    # break when the catalog becomes fully reviewed.
    assert "1 of 1 topics" in note
    assert "the remaining 0" not in note


def test_review_status_note_handles_an_empty_catalog(tmp_path, monkeypatch):
    """An empty catalog must not claim 'all 0 topics are still unreviewed'."""
    monkeypatch.setattr(release_notes, "REPO", tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "topic-catalog.json").write_text(
        json.dumps([]), encoding="utf-8"
    )
    note = release_notes._review_status_note()
    assert "no topic entries" in note
    assert "unreviewed" not in note


def test_review_status_note_handles_a_null_review_status(tmp_path, monkeypatch):
    """A catalog entry with review_status: null must not crash the note."""
    monkeypatch.setattr(release_notes, "REPO", tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "topic-catalog.json").write_text(
        json.dumps(
            [
                {"review_status": "verified"},
                {"review_status": None},
                {"review_status": "needs-review"},
            ]
        ),
        encoding="utf-8",
    )
    note = release_notes._review_status_note()
    assert "1 of 3 topics" in note
    assert "`needs-review`" in note


def test_review_status_note_handles_no_verified_topics(tmp_path, monkeypatch):
    """With nothing verified the note must not claim needs-review blindly."""
    monkeypatch.setattr(release_notes, "REPO", tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "topic-catalog.json").write_text(
        json.dumps([{"review_status": "unreviewed"}, {"review_status": None}]),
        encoding="utf-8",
    )
    note = release_notes._review_status_note()
    assert "0 of 2 topics" in note
    assert "`unreviewed`" in note
    assert "`needs-review`" not in note


def test_source_verification_doc_check_rejects_an_unknown_row(tmp_path):
    """A typo'd count row must be reported, not silently ignored."""
    _write_review_doc(
        tmp_path,
        "## Current Counts\n\n"
        "| `review_status: verified` | 1 |\n"
        "| `review_status: needs-review` | 1 |\n"
        "| `review_status: unreviewed` | 0 |\n"
        "| `reviewed_at` non-null | 1 |\n"
        "| `primary_sources` non-empty | 1 |\n"
        "| `review_status: bogus` | 42 |\n",
        TWO_TOPIC_CATALOG,
    )
    check = validate_release.check_review_status_doc(tmp_path)
    assert check.problems
    assert any("unrecognised count row" in p for p in check.problems)


def test_source_verification_doc_check_allows_a_heading_suffix(tmp_path):
    """A heading with trailing text must still be found."""
    _write_review_doc(
        tmp_path,
        "## Current Counts (from the catalog)\n\n"
        "| `review_status: verified` | 1 |\n"
        "| `review_status: needs-review` | 1 |\n"
        "| `review_status: unreviewed` | 0 |\n"
        "| `reviewed_at` non-null | 1 |\n"
        "| `primary_sources` non-empty | 1 |\n",
        TWO_TOPIC_CATALOG,
    )
    check = validate_release.check_review_status_doc(tmp_path)
    assert check.problems == [], check.problems


def test_source_verification_doc_check_skips_fenced_examples(tmp_path):
    """An example table inside a code fence is documentation, not counts."""
    _write_review_doc(
        tmp_path,
        "## Current Counts\n\n"
        "| `review_status: verified` | 1 |\n"
        "| `review_status: needs-review` | 1 |\n"
        "| `review_status: unreviewed` | 0 |\n"
        "| `reviewed_at` non-null | 1 |\n"
        "| `primary_sources` non-empty | 1 |\n"
        "\n```markdown\n"
        "| `review_status: verified` | 99 |\n"
        "| `review_status: bogus` | 42 |\n"
        "```\n",
        TWO_TOPIC_CATALOG,
    )
    check = validate_release.check_review_status_doc(tmp_path)
    assert check.problems == [], check.problems
