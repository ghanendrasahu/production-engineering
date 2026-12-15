#!/usr/bin/env python3
"""Generate release notes from the CHANGELOG plus verification instructions.

The release workflow uses this instead of GitHub's generated notes so the
published release always includes the changelog section, artifact list,
verification commands, and upgrade steps.

Usage:
    python scripts/release_notes.py --version 2.1.0 --output dist/RELEASE_NOTES.md
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHANGELOG = REPO / "CHANGELOG.md"


def extract_section(version: str, changelog: Path = CHANGELOG) -> str:
    text = changelog.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"(?ms)^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)"
    )
    match = pattern.search(text)
    if not match:
        raise ValueError(f"CHANGELOG.md has no section for {version}")
    body = match.group(1).strip()
    if not body:
        raise ValueError(f"CHANGELOG.md section for {version} is empty")
    return body


def render(
    version: str,
    *,
    changelog: Path = CHANGELOG,
    validation_report: Path | None = None,
    run_url: str | None = None,
) -> str:
    section = extract_section(version, changelog)
    if run_url is None:
        server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
        repo = os.environ.get(
            "GITHUB_REPOSITORY", "ghanendrasahu/production-engineering"
        )
        run_id = os.environ.get("GITHUB_RUN_ID")
        if run_id:
            run_url = f"{server}/{repo}/actions/runs/{run_id}"

    lines = [
        f"# v{version}",
        "",
        section,
        "",
        "## Release artifacts",
        "",
        f"- `production-engineering-v{version}.zip` — filtered source bundle",
        f"- `release-manifest.json` — version, source commit, build time, topic count, validation status, payload and ZIP SHA-256",
        f"- `release-validation.json` — machine-readable release gate report",
        "- `sbom.spdx.json` — SPDX software bill of materials",
        "- `SHA256SUMS` — checksums for every published asset",
        "",
        "## Verify the release",
        "",
        "```bash",
        f"mkdir -p /tmp/verify-v{version} && cd /tmp/verify-v{version}",
        "gh release download v" + version + " \\",
        "  --repo ghanendrasahu/production-engineering --dir .",
        "sha256sum -c SHA256SUMS",
        "",
        f"gh attestation verify production-engineering-v{version}.zip \\",
        "  --repo ghanendrasahu/production-engineering",
        "",
        "python - <<'PY'",
        "import json, hashlib",
        "manifest = json.load(open('release-manifest.json'))",
        "digest = hashlib.sha256(",
        f"    open('production-engineering-v{version}.zip', 'rb').read()",
        ").hexdigest()",
        "assert manifest['artifact_sha256'] == digest",
        "print('manifest digest matches ZIP')",
        "PY",
        "```",
        "",
        "A checksum match proves integrity, not correctness. Attestation verification proves which workflow and tag built the asset. External links and per-topic facts are not independently reviewed; see `audit/v2.1.0-audit.md` and `docs/source-verification.md`.",
        "",
        "## Upgrade from v2.0.0",
        "",
        "No topic IDs, titles, slugs, or catalog fields were renamed or renumbered. Upgrade by checking out the tag and replacing your local skill copy:",
        "",
        "```bash",
        "git fetch --tags",
        "git checkout v" + version,
        "# then copy .agents/skills/production-engineering into your agent's",
        "# skills directory, or keep using the checkout directly",
        "python -m pe_cli version",
        "```",
        "",
    ]
    if validation_report and validation_report.is_file():
        try:
            report = json.loads(validation_report.read_text(encoding="utf-8"))
            lines += [
                "## Release gate result",
                "",
                f"- Status: **{report.get('status', 'unknown')}**",
                f"- Blocking findings: {len(report.get('blocking', []))}",
                f"- Warnings: {len(report.get('warnings', []))}",
                "",
                "Warnings are intentionally non-blocking and documented in the audit record.",
                "",
            ]
        except (OSError, json.JSONDecodeError):
            lines += [
                "## Release gate result",
                "",
                "The validation report could not be parsed; see the attached `release-validation.json`.",
                "",
            ]
    if run_url:
        lines += [f"Build run: {run_url}", ""]
    review_note = _review_status_note()
    lines += [
        "## Known limitations",
        "",
        "- Live agent sessions are only claimed when explicitly recorded; see `docs/agent-test-results.md` for the current matrix.",
        "- External links are checked for reachability by a warn-only weekly workflow; a 200 response is not a fact-check.",
        review_note,
        "",
    ]
    return "\n".join(lines)


def _review_status_note() -> str:
    """Describe the catalog's review state, derived from the catalog itself.

    The wording is scoped to "the catalog as of this build" so it cannot be
    read as contradicting the historical CHANGELOG section for an older
    release, which describes the state at that release.
    """
    catalog = REPO / "docs" / "topic-catalog.json"
    try:
        entries = json.loads(catalog.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return (
            "The topic catalog could not be read, so its review state is not "
            "stated here; see `docs/topic-catalog.json`."
        )
    if not isinstance(entries, list):
        return (
            "The topic catalog is not a JSON list, so its review state is not "
            "stated here; see `docs/topic-catalog.json`."
        )
    topics = [e for e in entries if isinstance(e, dict)]
    total = len(topics)
    if total == 0:
        return (
            "The topic catalog contains no topic entries, so its review state "
            "is not stated here; see `docs/topic-catalog.json`."
        )
    verified = [e for e in topics if e.get("review_status") == "verified"]
    pending = [e for e in topics if e.get("review_status") != "verified"]
    if not verified:
        statuses = sorted(
            {
                str(e.get("review_status"))
                for e in pending
                if e.get("review_status") is not None
            }
        )
        status_text = ", ".join(f"`{s}`" for s in statuses) or "unreviewed"
        return (
            f"In the topic catalog as of this build, 0 of {total} topics carry "
            f"a recorded source review; all {total} are still {status_text} "
            "with empty `primary_sources` until a review is recorded."
        )
    if not pending:
        return (
            f"In the topic catalog as of this build, {total} of {total} topics "
            "carry a recorded source review (`review_status: verified` with "
            "`primary_sources`). No human external reviewer has countersigned "
            "any of them."
        )
    statuses = sorted(
        {
            str(e.get("review_status"))
            for e in pending
            if e.get("review_status") is not None
        }
    )
    status_text = ", ".join(f"`{s}`" for s in statuses) or "unreviewed"
    return (
        f"In the topic catalog as of this build, {len(verified)} of "
        f"{total} topics carry a recorded source review "
        "(`review_status: verified` with `primary_sources`); the remaining "
        f"{len(pending)} are still {status_text} with empty "
        "`primary_sources`. No human external reviewer has countersigned any of them."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True, help="release version, e.g. 2.1.0")
    parser.add_argument("--output", type=Path, help="write Markdown here")
    parser.add_argument("--validation-report", type=Path)
    parser.add_argument("--run-url")
    args = parser.parse_args(argv)
    try:
        content = render(
            args.version.lstrip("v"),
            validation_report=args.validation_report,
            run_url=args.run_url,
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        sys.stdout.write(content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
