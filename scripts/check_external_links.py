#!/usr/bin/env python3
"""Check external links in topic "Further reading" sections.

Scope:
  - Only section 24 ("Further reading and authoritative references") of each
    topic file is scanned. Narrative links elsewhere are out of scope.
  - Example/placeholder hosts (example.com, example.org, *.example, localhost,
    loopback, *.invalid, *.test, *.local) are skipped by design.
  - HTTP 403/405/429 responses are reported as "restricted", not "broken":
    bot protection is common and must not be treated as a dead source.

Modes:
  --offline     parse and report without network access (default in tests)
  (default)     perform network checks with HEAD, falling back to GET
  --warn-only   always exit 0 (used by the first-release-cycle CI job)
  --strict      exit 1 if any link is "broken" (manual use only)

Outputs JSON and/or Markdown; the CI workflow uploads the report as an artifact.

Usage:
    python scripts/check_external_links.py --offline --json /tmp/links.json
    python scripts/check_external_links.py --json links.json --markdown links.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parent.parent
TOPICS = REPO / ".agents" / "skills" / "production-engineering" / "topics"
DEFAULT_ALLOWLIST = REPO / "scripts" / "external_link_allowlist.txt"
USER_AGENT = "production-engineering-link-check/1.0 (+https://github.com/ghanendrasahu/production-engineering)"

URL_RE = re.compile(r"https?://[^\s<>\"'\]\)]+")
SECTION_24_RE = re.compile(
    r"^## 24\. Further reading and authoritative references\s*$(.*?)(?=^## |\Z)",
    re.S | re.M,
)
TRAILING = ".,;:!?"

IGNORED_HOSTS = {"example.com", "example.org", "example.net", "localhost", "127.0.0.1", "0.0.0.0", "::1"}
IGNORED_SUFFIXES = (
    ".example.com",
    ".example.org",
    ".example.net",
    ".example",
    ".invalid",
    ".test",
    ".local",
)


def ignored_host(host: str) -> bool:
    host = host.lower().strip(".")
    if host in IGNORED_HOSTS:
        return True
    return host.endswith(IGNORED_SUFFIXES)


def extract_section_24(text: str) -> str:
    match = SECTION_24_RE.search(text)
    return match.group(1) if match else ""


def extract_links(text: str, allowlist: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Return (links_to_check, skipped_example_links) for one topic document."""
    section_text = extract_section_24(text)
    found: list[str] = []
    skipped: list[str] = []
    seen: set[str] = set()
    for raw in URL_RE.findall(section_text):
        url = raw.rstrip(TRAILING)
        if url in seen:
            continue
        seen.add(url)
        host = urlparse(url).hostname or ""
        if ignored_host(host):
            skipped.append(url)
            continue
        if allowlist and url in allowlist:
            skipped.append(url)
            continue
        found.append(url)
    return found, skipped


def collect(allowlist: set[str] | None = None) -> dict:
    topics = []
    all_links: list[str] = []
    all_skipped: list[str] = []
    for path in sorted(TOPICS.glob("[0-9][0-9][0-9]-*.md")):
        links, skipped = extract_links(path.read_text(encoding="utf-8"), allowlist)
        topics.append(
            {
                "topic": int(path.name[:3]),
                "file": path.name,
                "links": links,
                "skipped_examples": skipped,
            }
        )
        all_links.extend(links)
        all_skipped.extend(skipped)
    unique = sorted(set(all_links))
    return {
        "topics": topics,
        "links": unique,
        "skipped": sorted(set(all_skipped)),
    }


def probe(url: str, timeout: float) -> dict:
    result = {"url": url, "status": None, "outcome": "error", "detail": ""}
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                result.update(
                    status=response.status,
                    outcome="ok" if response.status < 400 else "broken",
                    detail=response.reason or "",
                )
                return result
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 405, 429):
                result.update(
                    status=exc.code,
                    outcome="restricted",
                    detail="bot protection or method restriction; not treated as broken",
                )
                return result
            if method == "HEAD" and exc.code in (400, 404, 500, 501):
                continue  # some servers reject HEAD; retry with GET
            result.update(status=exc.code, outcome="broken", detail=str(exc.reason))
            return result
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if method == "HEAD":
                continue
            result.update(outcome="unreachable", detail=str(exc)[:200])
            return result
    return result


def check_all(links: list[str], timeout: float, workers: int) -> list[dict]:
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda url: probe(url, timeout), links))
    return results


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    lines = [
        "# External Link Report",
        "",
        f"Generated: {report['generated_at']}  ",
        f"Mode: {'offline (no requests)' if report['offline'] else 'live'}  ",
        f"Scope: section 24 (Further reading) of {summary['topics']} topics",
        "",
        "## Summary",
        "",
        "| Total | OK | Restricted | Broken | Unreachable | Skipped examples |",
        "|---|---|---|---|---|---|",
        f"| {summary['total']} | {summary['ok']} | {summary['restricted']} | "
        f"{summary['broken']} | {summary['unreachable']} | {summary['skipped']} |",
        "",
        "`restricted` means the server refused the check (403/405/429); it is not " +
        "treated as broken. `skipped` covers example/placeholder hosts only.",
        "",
        "## Broken / Unreachable",
        "",
    ]
    bad = [r for r in report["results"] if r["outcome"] in ("broken", "unreachable")]
    if bad:
        lines += ["| URL | Status | Outcome | Detail |", "|---|---|---|---|"]
        for item in bad:
            detail = (item["detail"] or "").replace("|", "\\|")[:160]
            lines.append(
                f"| {item['url']} | {item['status'] or ''} | {item['outcome']} | {detail} |"
            )
    else:
        lines.append("None.")
    lines += [
        "",
        "## Method and Limitations",
        "",
        "- Only `## 24. Further reading and authoritative references` is scanned.",
        "- Example domains and localhost are ignored by design.",
        "- This report is **warn-only** during the first release cycle; network",
        "  failures do not block merges.",
        "- A link returning 200 is reachable, not independently fact-checked.",
        "",
    ]
    return "\n".join(lines)


def load_allowlist(path: Path | None) -> set[str]:
    if not path or not path.exists():
        return set()
    return {
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="parse only; no requests")
    parser.add_argument("--warn-only", action="store_true", help="always exit 0")
    parser.add_argument("--strict", action="store_true", help="exit 1 on broken links")
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--json", type=Path, help="write JSON report")
    parser.add_argument("--markdown", type=Path, help="write Markdown report")
    parser.add_argument(
        "--allowlist",
        type=Path,
        nargs="?",
        const=DEFAULT_ALLOWLIST,
        default=None,
        help="optional URL allowlist to skip (omit value for the default file)",
    )
    args = parser.parse_args()

    allowlist = load_allowlist(args.allowlist)
    data = collect(allowlist)
    results = (
        [{"url": url, "status": None, "outcome": "unchecked", "detail": "offline mode"} for url in data["links"]]
        if args.offline
        else check_all(data["links"], args.timeout, args.workers)
    )

    counts = {"ok": 0, "restricted": 0, "broken": 0, "unreachable": 0}
    for item in results:
        if item["outcome"] in counts:
            counts[item["outcome"]] += 1
    report = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "offline": args.offline,
        "scope": "section-24 further-reading",
        "summary": {
            "topics": len(data["topics"]),
            "total": len(data["links"]),
            "skipped": len(data["skipped"]),
            **counts,
        },
        "topics": data["topics"],
        "skipped": data["skipped"],
        "results": results,
    }

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(render_markdown(report), encoding="utf-8")

    print(
        f"external links: {report['summary']['total']} checked, "
        f"{counts['ok']} ok, {counts['restricted']} restricted, "
        f"{counts['broken']} broken, {counts['unreachable']} unreachable, "
        f"{len(data['skipped'])} example/allowlisted skipped"
    )
    for item in results:
        if item["outcome"] in ("broken", "unreachable"):
            print(f" - {item['outcome']}: {item['url']} ({item['status']}) {item['detail']}")

    if args.strict and (counts["broken"] or counts["unreachable"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
