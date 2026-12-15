#!/usr/bin/env python3
"""Validate a production-engineering release before it is tagged or published.

The validator is intentionally self-contained (stdlib only) and offline. It
checks the parts of a release that can be established from the repository:

- supported topic count, numbering, unique filenames, and catalog schema
- generated topic index and catalog are not stale
- skill structure and required topic sections
- relative Markdown links resolve
- no credential-like patterns or machine-local absolute paths
- version-bearing files and release metadata agree
- the release workflow still builds, validates, attests, and publishes

Warnings (for example "no topic has an independent review yet") are reported
separately and do not fail the release. Blocking failures exit nonzero.

Usage:
    python scripts/validate_release.py
    python scripts/validate_release.py --version 2.1.0 --output reports/release.json
    python scripts/validate_release.py --manifest dist/release-manifest.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any, Iterable

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from pe_cli.catalog import (  # noqa: E402
    CatalogError,
    load_catalog,
    validate_catalog,
)

SKILL_DIR = REPO / ".agents" / "skills" / "production-engineering"
SKILL_MD = SKILL_DIR / "SKILL.md"
TOPICS_DIR = SKILL_DIR / "topics"
CATALOG = REPO / "docs" / "topic-catalog.json"
CATALOG_MD = REPO / "docs" / "topic-catalog.md"
INDEX_MD = REPO / "docs" / "topic-index.md"
CHANGELOG = REPO / "CHANGELOG.md"
CITATION = REPO / "CITATION.cff"
README = REPO / "README.md"
PYPROJECT = REPO / "pyproject.toml"
RELEASE_WORKFLOW = REPO / ".github" / "workflows" / "release.yml"

SEMVER = re.compile(r"^v?(\d+\.\d+\.\d+(?:-[0-9A-Za-z][0-9A-Za-z.-]*)?)$")
TOPIC_FILE = re.compile(r"^(\d{3})-([a-z0-9-]+)\.md$")
LINK = re.compile(r"\]\(([^)]+)\)")
ABSOLUTE_PATH_PATTERNS = [
    re.compile(r"(?<![\w.])/home/[A-Za-z0-9._-]+/"),
    re.compile(r"(?<![\w.])/Users/[A-Za-z0-9._-]+/"),
    re.compile(r"(?<![\w.])/root/"),
    re.compile(r"[A-Za-z]:\\\\Users\\\\[^\\\s]+"),
]

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "build",
    "reports",
    "tests",
    "coverage",
}
TEXT_SUFFIXES = {".md", ".py", ".yml", ".yaml", ".txt", ".toml", ".json", ".cff"}

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?<![\w.])password\s*[:=]\s*['\"][^'\"]{8,}", re.I),
]

REQUIRED_SKILL_FILES = (
    "SKILL.md",
    "topics",
    "references",
    "workflows",
    "templates",
)

MANIFEST_FIELDS = (
    "release_version",
    "source_commit_sha",
    "build_timestamp",
    "repository_url",
    "topic_count",
    "artifact_sha256",
    "artifact_sha256_scope",
    "validation_status",
)


class ReleaseCheck:
    def __init__(
        self,
        name: str,
        problems: Iterable[str] = (),
        *,
        blocking: bool = True,
        warnings: Iterable[str] = (),
    ) -> None:
        self.name = name
        self.problems = list(problems)
        self.warnings = list(warnings)
        self.blocking = blocking

    @property
    def status(self) -> str:
        if self.blocking and self.problems:
            return "fail"
        if self.problems or self.warnings:
            return "warn"
        return "pass"

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "blocking": self.blocking,
            "problems": self.problems,
            "warnings": self.warnings,
        }


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def normalize_version(value: str) -> str:
    match = SEMVER.match(value.strip())
    if not match:
        raise ValueError(f"invalid version {value!r}; expected X.Y.Z or vX.Y.Z")
    return match.group(1)


def discover_version() -> str:
    text = _read(SKILL_MD)
    match = re.search(r"\*\*Version:\*\*\s+(\d+\.\d+\.\d+)", text)
    if not match:
        raise ValueError("SKILL.md has no **Version:** X.Y.Z line")
    return match.group(1)


def iter_text_files(repo: Path = REPO) -> Iterable[Path]:
    for path in repo.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if SKIP_DIRS & set(path.parts):
            continue
        yield path


def _rel(path: Path, repo: Path) -> str:
    return path.relative_to(repo).as_posix()


def check_version_metadata(version: str, repo: Path = REPO) -> ReleaseCheck:
    problems: list[str] = []
    warnings: list[str] = []

    skill = repo / ".agents/skills/production-engineering/SKILL.md"
    citation = repo / "CITATION.cff"
    changelog = repo / "CHANGELOG.md"
    readme = repo / "README.md"
    pyproject = repo / "pyproject.toml"

    skill_text = _read(skill)
    match = re.search(r"\*\*Version:\*\*\s+(\d+\.\d+\.\d+)", skill_text)
    if not match or match.group(1) != version:
        problems.append(f"SKILL.md version does not match {version}")

    citation_text = _read(citation)
    match = re.search(r"(?m)^version:\s*\"?(\d+\.\d+\.\d+)\"?\s*$", citation_text)
    if not match or match.group(1) != version:
        problems.append(f"CITATION.cff version does not match {version}")

    changelog_text = _read(changelog)
    heading = re.search(
        rf"(?m)^## \[({re.escape(version)})\] [—\-] (\d{{4}}-\d{{2}}-\d{{2}})$",
        changelog_text,
    )
    if not heading:
        problems.append(f"CHANGELOG.md has no dated entry for {version}")
    else:
        try:
            date.fromisoformat(heading.group(2))
        except ValueError:
            problems.append("CHANGELOG.md release date is not a valid ISO date")

    readme_text = _read(readme)
    match = re.search(
        r"Current tagged release:\s*\*\*v(\d+\.\d+\.\d+)\*\*", readme_text
    )
    if not match or match.group(1) != version:
        problems.append(f"README.md current tagged release does not match {version}")

    pyproject_text = _read(pyproject)
    match = re.search(r"(?m)^version\s*=\s*\"(\d+\.\d+\.\d+)\"\s*$", pyproject_text)
    if not match or match.group(1) != version:
        problems.append(f"pyproject.toml version does not match {version}")

    citation_date = re.search(
        r"(?m)^date-released:\s*\"?(\d{4}-\d{2}-\d{2})\"?\s*$", citation_text
    )
    if heading and citation_date and citation_date.group(1) != heading.group(2):
        problems.append(
            "CITATION.cff date-released differs from CHANGELOG release date"
        )

    if f"| {version} |" not in (repo / "docs" / "releasing.md").read_text(
        encoding="utf-8"
    ):
        warnings.append("docs/releasing.md release history has no row for this version")

    return ReleaseCheck("version metadata", problems, warnings=warnings)


def check_topics(expected_count: int, repo: Path = REPO) -> ReleaseCheck:
    problems: list[str] = []
    topics_dir = repo / ".agents/skills/production-engineering/topics"
    files = sorted(topics_dir.glob("[0-9][0-9][0-9]-*.md"))
    if len(files) != expected_count:
        problems.append(f"expected {expected_count} topic files, found {len(files)}")

    seen: dict[int, str] = {}
    names: set[str] = set()
    for path in files:
        match = TOPIC_FILE.match(path.name)
        if not match:
            problems.append(f"bad topic filename: {path.name}")
            continue
        number = int(match.group(1))
        if number in seen:
            problems.append(
                f"duplicate topic number {number}: {seen[number]}, {path.name}"
            )
        seen[number] = path.name
        if path.name in names:
            problems.append(f"duplicate topic filename: {path.name}")
        names.add(path.name)
        text = _read(path)
        fm = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
        if not fm:
            problems.append(f"{path.name}: missing frontmatter")
            continue
        topic_match = re.search(r"(?m)^topic:\s*(\d+)\s*$", fm.group(1))
        if not topic_match or int(topic_match.group(1)) != number:
            problems.append(f"{path.name}: frontmatter topic does not match filename")

    expected_ids = set(range(1, expected_count + 1))
    if set(seen) != expected_ids:
        missing = sorted(expected_ids - set(seen))
        extra = sorted(set(seen) - expected_ids)
        if missing:
            problems.append(f"missing topic ids: {missing}")
        if extra:
            problems.append(f"unexpected topic ids: {extra}")
    return ReleaseCheck("topic numbering and filenames", problems)


def check_catalog(expected_count: int, repo: Path = REPO) -> ReleaseCheck:
    problems: list[str] = []
    try:
        entries = load_catalog(repo / "docs" / "topic-catalog.json")
    except CatalogError as exc:
        return ReleaseCheck("topic catalog", [str(exc)])
    problems.extend(validate_catalog(entries, repo=repo, expected_count=expected_count))
    if not (repo / "docs" / "topic-catalog.md").is_file():
        problems.append("docs/topic-catalog.md is missing")

    try:
        import scripts.generate_topic_catalog as catalog_gen

        generated = catalog_gen.build_catalog()
        if generated != entries:
            problems.append(
                "docs/topic-catalog.json is stale — run "
                "python scripts/generate_topic_catalog.py"
            )
    except Exception as exc:  # noqa: BLE001 — report, do not crash validation
        problems.append(f"could not verify catalog drift: {type(exc).__name__}")

    return ReleaseCheck("topic catalog", problems)


def check_generated_index(repo: Path = REPO) -> ReleaseCheck:
    problems: list[str] = []
    index_path = repo / "docs" / "topic-index.md"
    if not index_path.is_file():
        return ReleaseCheck("generated topic index", ["docs/topic-index.md is missing"])
    try:
        import scripts.generate_topic_index as index_gen

        expected = index_gen.render()
        if _read(index_path) != expected:
            problems.append(
                "docs/topic-index.md is stale — run "
                "python scripts/generate_topic_index.py"
            )
    except Exception as exc:  # noqa: BLE001
        problems.append(f"could not verify topic index drift: {type(exc).__name__}")
    return ReleaseCheck("generated topic index", problems)


def check_skill_structure(repo: Path = REPO) -> ReleaseCheck:
    problems: list[str] = []
    skill_dir = repo / ".agents/skills/production-engineering"
    for name in REQUIRED_SKILL_FILES:
        if not (skill_dir / name).exists():
            problems.append(f"skill is missing {name}")

    skill_md = skill_dir / "SKILL.md"
    text = _read(skill_md)
    front = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not front:
        problems.append("SKILL.md has no YAML frontmatter")
    else:
        for key in ("name:", "description:"):
            if key not in front.group(1):
                problems.append(f"SKILL.md frontmatter is missing {key}")

    if "## Decision Framework" not in text and "Decision Framework" not in text:
        problems.append("SKILL.md does not define a decision framework")
    if "CRITICAL" not in text or "HIGH" not in text:
        problems.append("SKILL.md does not define CRITICAL/HIGH severity")

    # Reuse the canonical section list rather than keeping a second copy.
    try:
        from scripts.validate_skills import REQUIRED_SECTIONS
    except Exception:  # noqa: BLE001
        REQUIRED_SECTIONS = ()
    if REQUIRED_SECTIONS:
        for path in sorted((skill_dir / "topics").glob("[0-9][0-9][0-9]-*.md")):
            topic_text = _read(path)
            for section in REQUIRED_SECTIONS:
                if section not in topic_text:
                    problems.append(f"{path.name}: missing section {section!r}")
                    break
    return ReleaseCheck("skill structure", problems)


def check_links(repo: Path = REPO) -> ReleaseCheck:
    problems: list[str] = []
    for path in iter_text_files(repo):
        if path.suffix.lower() != ".md":
            continue
        text = _read(path)
        for target in LINK.findall(text):
            target = target.strip().split(" ", 1)[0]
            if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            if not target:
                continue
            resolved = (path.parent / target.split("#", 1)[0]).resolve()
            if not resolved.exists():
                problems.append(f"{_rel(path, repo)}: broken link -> {target}")
    return ReleaseCheck("relative Markdown links", problems)


def scan_secrets(paths: Iterable[Path]) -> list[str]:
    findings: list[str] = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            findings.append(f"{path}: unreadable ({type(exc).__name__})")
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                findings.append(f"{path.name}: credential-like pattern detected")
                break
    return findings


def scan_absolute_paths(paths: Iterable[Path]) -> list[str]:
    findings: list[str] = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        # Skip lines that merely *define* these patterns (this file's own
        # ABSOLUTE_PATH_PATTERNS, and the fragment list in
        # agent_compatibility_check.py); matching them would be a self-hit,
        # not a leaked machine-local path.
        scannable = "\n".join(
            line
            for line in text.splitlines()
            if "re.compile" not in line and "for frag in" not in line
        )
        for pattern in ABSOLUTE_PATH_PATTERNS:
            if pattern.search(scannable):
                findings.append(f"{path.name}: machine-local absolute path detected")
                break
    return findings


def check_secrets_and_paths(repo: Path = REPO) -> list[ReleaseCheck]:
    files = list(iter_text_files(repo))
    return [
        ReleaseCheck("credential scan", scan_secrets(files)),
        ReleaseCheck("machine-local absolute paths", scan_absolute_paths(files)),
    ]


def check_release_workflow(repo: Path = REPO) -> ReleaseCheck:
    path = repo / ".github" / "workflows" / "release.yml"
    if not path.is_file():
        return ReleaseCheck("release workflow", ["release.yml is missing"])
    text = _read(path)
    required = {
        "tag trigger": 'tags:\n      - "v*.*.*"',
        "release validator": "scripts/validate_release.py",
        "bundle builder": "scripts/build_release_bundle.py",
        "checksums": "SHA256SUMS",
        "manifest": "release-manifest.json",
        "attestation": "attest-build-provenance",
        "notes file": "--notes-file",
        "release publish": "gh release create",
        "tag ancestry guard": "git merge-base --is-ancestor",
    }
    problems = [
        f"release.yml is missing: {label}"
        for label, needle in required.items()
        if needle not in text
    ]
    return ReleaseCheck("release workflow", problems)


def check_review_status(repo: Path = REPO) -> ReleaseCheck:
    try:
        entries = load_catalog(repo / "docs" / "topic-catalog.json")
    except CatalogError as exc:
        return ReleaseCheck("independent review status", [str(exc)], blocking=False)
    needs_review = [e["id"] for e in entries if e["review_status"] == "needs-review"]
    verified = [e["id"] for e in entries if e["review_status"] == "verified"]
    warnings = []
    if needs_review:
        warnings.append(
            f"{len(needs_review)} topic(s) are review_status=needs-review; "
            "this is not an independent fact-check"
        )
    if verified:
        warnings.append(
            f"{len(verified)} topic(s) claim review_status=verified; "
            "confirm the review record exists"
        )
    warnings.append(
        "external links are checked for reachability only, warn-only, and are "
        "not fact-checked"
    )
    return ReleaseCheck("independent review status", warnings=warnings, blocking=False)


def check_review_status_doc(repo: Path = REPO) -> ReleaseCheck:
    """Keep the counts table in docs/source-verification.md in sync.

    The page claims its counts come from the catalog. This check makes that
    claim enforceable instead of aspirational: if a later review batch changes
    the catalog and nobody updates the table, the release gate says so.
    """
    doc = repo / "docs" / "source-verification.md"
    if not doc.is_file():
        return ReleaseCheck(
            "source verification doc", ["docs/source-verification.md is missing"]
        )
    try:
        entries = load_catalog(repo / "docs" / "topic-catalog.json")
    except CatalogError as exc:
        return ReleaseCheck("source verification doc", [str(exc)])
    text = _read(doc)
    expected = {
        "verified": sum(1 for e in entries if e["review_status"] == "verified"),
        "needs-review": sum(1 for e in entries if e["review_status"] == "needs-review"),
        "unreviewed": sum(1 for e in entries if e["review_status"] == "unreviewed"),
        "reviewed_at": sum(1 for e in entries if e.get("reviewed_at")),
        "sources": sum(1 for e in entries if e.get("primary_sources")),
    }
    problems: list[str] = []
    # Parse the markdown table into (label, count) pairs. The label cell is
    # compared after stripping backticks, so `review_status: verified` and
    # `reviewed_at` non-null both match cleanly.
    #
    # Only the table under "## Current Counts" is parsed, so an unrelated
    # table elsewhere in the page cannot supply or shadow a count. A
    # duplicated label inside that table is reported rather than silently
    # resolved last-wins, and an unrecognised label is reported rather than
    # ignored — a typo'd row must not pass unnoticed.
    section = re.search(r"(?ms)^## Current Counts[^\n]*\r?\n(.*?)(?=^## |\Z)", text)
    if section is None:
        return ReleaseCheck(
            "source verification doc",
            ["docs/source-verification.md: no '## Current Counts' section"],
        )
    expected_labels = {
        "review_status: verified": expected["verified"],
        "review_status: needs-review": expected["needs-review"],
        "review_status: unreviewed": expected["unreviewed"],
        "reviewed_at non-null": expected["reviewed_at"],
        "primary_sources non-empty": expected["sources"],
    }
    rows: dict[str, int] = {}
    duplicates: list[str] = []
    unknown: list[str] = []
    in_fence = False
    for line in section.group(1).splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            # A fenced code block may contain example table rows; they are
            # documentation, not the live counts.
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        label = cells[0].replace("`", "").strip()
        if not re.fullmatch(r"\d+", cells[1]):
            continue
        if label not in expected_labels:
            unknown.append(label)
            continue
        if label in rows:
            duplicates.append(label)
            continue
        rows[label] = int(cells[1])
    for label in duplicates:
        problems.append(
            f"docs/source-verification.md: duplicate count row for {label!r}"
        )
    for label in unknown:
        problems.append(
            f"docs/source-verification.md: unrecognised count row {label!r}"
        )
    for label, want in expected_labels.items():
        if label not in rows:
            problems.append(
                f"docs/source-verification.md: no count row found for {label!r}"
            )
            continue
        found = rows[label]
        if found != want:
            problems.append(
                f"docs/source-verification.md: {label} count says {found}, "
                f"catalog says {want}"
            )
    return ReleaseCheck("source verification doc", problems)


def check_agent_report(repo: Path = REPO) -> ReleaseCheck:
    path = repo / "docs" / "agent-test-results.md"
    if not path.is_file():
        return ReleaseCheck(
            "agent compatibility report", ["report is missing"], blocking=False
        )
    text = _read(path)
    match = re.search(r"Tested commit:\s*`?([0-9a-f]{7,40})`?", text, re.I)
    if not match:
        return ReleaseCheck(
            "agent compatibility report",
            ["report does not record a tested commit"],
            blocking=False,
        )
    warnings = []
    try:
        import subprocess

        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        ).stdout.strip()
        if head and not head.startswith(match.group(1)):
            warnings.append(
                f"agent report was generated at {match.group(1)[:12]}, "
                f"HEAD is {head[:12]}; regenerate before tagging"
            )
    except Exception:  # noqa: BLE001 — git may be unavailable in a source archive
        warnings.append("could not compare agent report commit with HEAD")
    return ReleaseCheck("agent compatibility report", warnings=warnings, blocking=False)


def check_manifest(path: Path, version: str, expected_count: int) -> ReleaseCheck:
    problems: list[str] = []
    try:
        data = json.loads(_read(path))
    except (OSError, json.JSONDecodeError) as exc:
        return ReleaseCheck("release manifest", [f"cannot read {path}: {exc}"])
    for field in MANIFEST_FIELDS:
        if field not in data:
            problems.append(f"manifest is missing {field}")
    if data.get("release_version") != version:
        problems.append("manifest release_version does not match requested version")
    if data.get("topic_count") != expected_count:
        problems.append("manifest topic_count does not match supported count")
    if not re.fullmatch(r"[0-9a-f]{40}", str(data.get("source_commit_sha", ""))):
        problems.append("manifest source_commit_sha is not a full 40-character SHA")
    if not re.fullmatch(r"[0-9a-f]{64}", str(data.get("artifact_sha256", ""))):
        problems.append("manifest artifact_sha256 is not a 64-character SHA-256")
    if not str(data.get("repository_url", "")).startswith("https://github.com/"):
        problems.append("manifest repository_url is not a GitHub HTTPS URL")
    return ReleaseCheck("release manifest", problems)


def build_report(
    *,
    version: str,
    expected_count: int = 111,
    repo: Path = REPO,
    manifest: Path | None = None,
) -> dict[str, Any]:
    checks = [
        check_version_metadata(version, repo),
        check_topics(expected_count, repo),
        check_catalog(expected_count, repo),
        check_generated_index(repo),
        check_skill_structure(repo),
        check_links(repo),
        *check_secrets_and_paths(repo),
        check_release_workflow(repo),
        check_agent_report(repo),
        check_review_status(repo),
        check_review_status_doc(repo),
    ]
    if manifest is not None:
        checks.append(check_manifest(manifest, version, expected_count))

    blocking = [
        f"{check.name}: {problem}"
        for check in checks
        if check.blocking
        for problem in check.problems
    ]
    warnings = [
        f"{check.name}: {warning}" for check in checks for warning in check.warnings
    ]
    return {
        "schema_version": "1.0",
        "version": version,
        "expected_topics": expected_count,
        "status": "fail" if blocking else "pass",
        "blocking": blocking,
        "warnings": warnings,
        "checks": [check.to_dict() for check in checks],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Release validation — v{report['version']}",
        "",
        f"**Status:** {report['status'].upper()}  ",
        f"**Blocking findings:** {len(report['blocking'])}  ",
        f"**Warnings:** {len(report['warnings'])}",
        "",
        "| Check | Status | Blocking |",
        "|---|---|---|",
    ]
    for check in report["checks"]:
        lines.append(
            f"| {check['name']} | {check['status']} | "
            f"{'yes' if check['blocking'] else 'no'} |"
        )
    if report["blocking"]:
        lines += ["", "## Blocking findings", ""]
        lines += [f"- {item}" for item in report["blocking"]]
    if report["warnings"]:
        lines += ["", "## Warnings", ""]
        lines += [f"- {item}" for item in report["warnings"]]
    lines += [
        "",
        "This report validates repository structure and metadata. It does not constitute an independent factual review of every topic or external source.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--version",
        help="release version to validate (default: version in SKILL.md)",
    )
    parser.add_argument(
        "--expected-topics",
        type=int,
        default=111,
        help="supported topic count (default: 111)",
    )
    parser.add_argument("--output", type=Path, help="write the JSON report here")
    parser.add_argument("--markdown", type=Path, help="write a Markdown report here")
    parser.add_argument(
        "--manifest",
        type=Path,
        help="also validate an existing release-manifest.json",
    )
    args = parser.parse_args(argv)

    version = ""
    try:
        version = normalize_version(args.version or discover_version())
    except ValueError as exc:
        parser.error(str(exc))

    repo = REPO
    report = build_report(
        version=version,
        expected_count=args.expected_topics,
        repo=repo,
        manifest=args.manifest,
    )

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(render_markdown(report), encoding="utf-8")

    print(f"Release validation — v{version}")
    for check in report["checks"]:
        print(
            f"  {check['status'].upper():<4} {check['name']} (blocking={check['blocking']})"
        )
        for problem in check["problems"]:
            print(f"       - {problem}")
    for warning in report["warnings"]:
        print(f"  WARN {warning}")
    print(
        f"status: {report['status']} — "
        f"{len(report['blocking'])} blocking, {len(report['warnings'])} warning(s)"
    )
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
