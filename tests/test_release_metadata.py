"""Release metadata consistency and release-workflow guardrails.

These tests fail when the version-bearing files drift apart or when the release
workflow stops producing the documented, validated, attested artifacts.
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / ".agents" / "skills" / "production-engineering" / "SKILL.md"
CITATION = REPO / "CITATION.cff"
CHANGELOG = REPO / "CHANGELOG.md"
README = REPO / "README.md"
PYPROJECT = REPO / "pyproject.toml"
RELEASE_WORKFLOW = REPO / ".github" / "workflows" / "release.yml"
RELEASE_DOC = REPO / "docs" / "releasing.md"

SEMVER = r"\d+\.\d+\.\d+"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _skill_version() -> str:
    match = re.search(rf"\*\*Version:\*\*\s+({SEMVER})", _read(SKILL))
    assert match, "SKILL.md is missing a **Version:** X.Y.Z line"
    return match.group(1)


def _citation_version() -> str:
    match = re.search(rf'(?m)^version:\s*"?({SEMVER})"?\s*$', _read(CITATION))
    assert match, "CITATION.cff is missing a version field"
    return match.group(1)


def _changelog_release() -> tuple[str, str]:
    match = re.search(
        rf"(?m)^## \[({SEMVER})\] [—-] (\d{{4}}-\d{{2}}-\d{{2}})$", _read(CHANGELOG)
    )
    assert match, "CHANGELOG.md has no dated released version heading"
    return match.group(1), match.group(2)


def _citation_date() -> str:
    match = re.search(
        r'(?m)^date-released:\s*"?(\d{4}-\d{2}-\d{2})"?\s*$', _read(CITATION)
    )
    assert match, "CITATION.cff is missing a date-released field"
    return match.group(1)


def _readme_version() -> str:
    match = re.search(rf"Current tagged release:\s*\*\*v({SEMVER})\*\*", _read(README))
    assert match, "README.md is missing 'Current tagged release: **vX.Y.Z**'"
    return match.group(1)


def _pyproject_version() -> str:
    match = re.search(rf'(?m)^version\s*=\s*"({SEMVER})"', _read(PYPROJECT))
    assert match, "pyproject.toml is missing a project version"
    return match.group(1)


def test_version_bearing_files_agree():
    versions = {
        "SKILL.md": _skill_version(),
        "CITATION.cff": _citation_version(),
        "CHANGELOG.md": _changelog_release()[0],
        "README.md": _readme_version(),
        "pyproject.toml": _pyproject_version(),
    }
    assert len(set(versions.values())) == 1, f"version drift: {versions}"


def test_citation_date_matches_changelog_release_date():
    _, changelog_date = _changelog_release()
    assert _citation_date() == changelog_date, (
        "CITATION.cff date-released differs from the latest CHANGELOG release date"
    )


def test_release_workflow_guards_validates_attests_and_notes():
    workflow = _read(RELEASE_WORKFLOW)
    for required in (
        'tags:\n      - "v*.*.*"',
        "Verify SemVer tag and main ancestry",
        "git merge-base --is-ancestor",
        "scripts/validate_release.py",
        "scripts/build_release_bundle.py",
        "pytest tests/ -q",
        "attest-build-provenance",
        "SHA256SUMS",
        "sbom.spdx.json",
        "release-manifest.json",
        "release-validation.json",
        "RELEASE_NOTES.md",
        'gh release create "$GITHUB_REF_NAME"',
        "--notes-file",
        "--prerelease",
    ):
        assert required in workflow, f"release.yml missing: {required}"


def test_release_runbook_is_present_and_linked():
    assert RELEASE_DOC.exists(), "docs/releasing.md is missing"
    assert "docs/releasing.md" in _read(README), "README does not link the release runbook"
    doc = _read(RELEASE_DOC)
    for required in (
        "Semantic Versioning",
        "Pre-release checklist",
        "Verification",
        "Rollback",
        "release-manifest.json",
    ):
        assert required in doc, f"docs/releasing.md missing section: {required}"
