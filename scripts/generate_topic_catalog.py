#!/usr/bin/env python3
"""Generate (or verify) the machine-readable topic catalog.

Outputs:
    docs/topic-catalog.json   machine-readable catalog (111 entries)
    docs/topic-catalog.md     human-readable view of the same data

The catalog is derived from the topic files' YAML frontmatter (topic, title,
category, status) plus the "What it is" paragraph. Metadata that has not been
independently reviewed is deliberately conservative:

    difficulty     "intermediate"  (all topics, until individually assessed)
    maturity       "stable"        (all topics, matching the v2 baseline)
    review_status  "needs-review"  (all topics)
    reviewed_at    null            (no per-topic review recorded)
    primary_sources []             (empty until independently verified)

Usage:
    python scripts/generate_topic_catalog.py            # write JSON + Markdown
    python scripts/generate_topic_catalog.py --check    # fail if either is stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / ".agents" / "skills" / "production-engineering"
TOPICS = SKILL / "topics"
JSON_DOC = REPO / "docs" / "topic-catalog.json"
MD_DOC = REPO / "docs" / "topic-catalog.md"

CATEGORY_NAMES = {
    "A": "Backend Architecture & API Engineering",
    "B": "Database Engineering & Distributed Systems",
    "C": "Deployment & Production Operations",
    "D": "Security Engineering",
    "E": "Database Lifecycle",
    "F": "Disaster Recovery & Reliability",
    "G": "Performance Engineering",
    "H": "Networking & Communication",
    "I": "Infrastructure & Build Engineering",
    "J": "Production Incident Management",
}

# Conservative role mapping derived from category membership and stable topic
# titles. Roles describe who typically owns the topic; they are not claims
# about the audience or about required experience.
CATEGORY_ROLES = {
    "A": ["backend-engineer", "software-engineer"],
    "B": ["backend-engineer", "database-engineer", "software-engineer"],
    "C": ["platform-engineer", "software-engineer", "sre"],
    "D": ["backend-engineer", "security-engineer"],
    "E": ["backend-engineer", "database-engineer"],
    "F": ["platform-engineer", "sre"],
    "G": ["backend-engineer", "performance-engineer"],
    "H": ["backend-engineer", "network-engineer"],
    "I": ["devops-engineer", "platform-engineer"],
    "J": ["engineering-manager", "sre"],
}

TITLE_ROLE_RULES = [
    (
        {
            "Kubernetes",
            "Terraform",
            "Helm Charts",
            "Infrastructure as Code",
            "Build Caching",
            "Dependency Hell",
        },
        ["platform-engineer"],
    ),
    (
        {"On-Call", "Postmortems", "Production Incidents"},
        ["incident-commander", "sre"],
    ),
    (
        {"Secrets Management", "IAM", "OAuth", "JWT Rotation", "TLS", "WAF", "CORS", "CSRF", "SQL Injection", "XSS", "SSRF", "DDoS Protection"},
        ["security-engineer"],
    ),
]


def topic_files() -> list[Path]:
    files = sorted(TOPICS.glob("[0-9][0-9][0-9]-*.md"))
    if len(files) != 111:
        raise SystemExit(f"expected 111 topic files, found {len(files)}")
    return files


def parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not match:
        raise ValueError("missing YAML frontmatter")
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def extract_summary(text: str) -> str:
    """Return the first paragraph of section 2 ("What it is")."""
    match = re.search(
        r"^## 2\. What it is\s*$(.*?)(?=^## |\Z)", text, re.S | re.M
    )
    if not match:
        raise ValueError("missing '## 2. What it is' section")
    for block in re.split(r"\n\s*\n", match.group(1)):
        paragraph = " ".join(line.strip() for line in block.splitlines()).strip()
        if paragraph and not paragraph.startswith("#"):
            return paragraph
    raise ValueError("empty 'What it is' section")


def roles_for(category: str, title: str) -> list[str]:
    roles = set(CATEGORY_ROLES[category])
    for titles, extra in TITLE_ROLE_RULES:
        if title in titles:
            roles.update(extra)
    return sorted(roles)


def build_catalog() -> list[dict]:
    catalog = []
    for path in topic_files():
        text = path.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        number = int(fm["topic"])
        title = fm["title"]
        category = fm["category"]
        if number != int(path.name[:3]):
            raise SystemExit(f"{path.name}: frontmatter topic != filename")
        if category not in CATEGORY_NAMES:
            raise SystemExit(f"{path.name}: unknown category {category!r}")
        catalog.append(
            {
                "id": number,
                "title": title,
                "category": category,
                "path": path.relative_to(REPO).as_posix(),
                "difficulty": "intermediate",
                "maturity": "stable",
                "roles": roles_for(category, title),
                "primary_sources": [],
                "reviewed_at": None,
                "review_status": "needs-review",
                "summary": extract_summary(text),
            }
        )
    ids = [entry["id"] for entry in catalog]
    if ids != list(range(1, 112)):
        raise SystemExit("catalog ids are not exactly 1..111")
    return catalog


def render_json(catalog: list[dict]) -> str:
    return json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"


def render_markdown(catalog: list[dict]) -> str:
    lines = [
        "# Topic Catalog",
        "",
        "Machine-readable source: [`docs/topic-catalog.json`](topic-catalog.json). "
        + "Both files are generated from the topic frontmatter by "
        + "`scripts/generate_topic_catalog.py` and checked for drift in CI.",
        "",
        "## Metadata policy",
        "",
        "These values are deliberately conservative until a topic is individually reviewed:",
        "",
        "| Field | Value | Meaning |",
        "|---|---|---|",
        "| `difficulty` | `intermediate` | Not individually assessed |",
        "| `maturity` | `stable` | Structurally stable; content review may still be pending |",
        "| `review_status` | `needs-review` | No independent review recorded |",
        "| `reviewed_at` | `null` | No review date recorded |",
        "| `primary_sources` | `[]` | Empty until sources are independently verified |",
        "",
        "`roles` are derived from category ownership and stable topic titles. "
        + "They describe which functions usually own the topic; they are not "
        + "claims about required experience.",
        "",
        "**Do not treat this catalog as a fact-check record.** It records "
        + "structure and review state only.",
        "",
        f"## All topics ({len(catalog)})",
        "",
        "| ID | Title | Category | Difficulty | Maturity | Review | Roles |",
        "|---|---|---|---|---|---|---|",
    ]
    for entry in catalog:
        category = f"{entry['category']} — {CATEGORY_NAMES[entry['category']]}"
        roles = ", ".join(entry["roles"])
        lines.append(
            f"| {entry['id']} | [{entry['title']}](../{entry['path']}) | {category} | "
            f"{entry['difficulty']} | {entry['maturity']} | {entry['review_status']} | {roles} |"
        )
    lines += [
        "",
        "## Role bundles",
        "",
        "See [`docs/role-bundles.md`](role-bundles.md) for topic sets grouped by role.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check", action="store_true", help="fail if generated files are stale"
    )
    args = parser.parse_args()

    catalog = build_catalog()
    json_text = render_json(catalog)
    md_text = render_markdown(catalog)

    if args.check:
        stale = []
        if not JSON_DOC.exists() or JSON_DOC.read_text(encoding="utf-8") != json_text:
            stale.append(JSON_DOC.relative_to(REPO).as_posix())
        if not MD_DOC.exists() or MD_DOC.read_text(encoding="utf-8") != md_text:
            stale.append(MD_DOC.relative_to(REPO).as_posix())
        if stale:
            print(
                "topic catalog is out of date: "
                + ", ".join(stale)
                + " — run: python scripts/generate_topic_catalog.py"
            )
            return 1
        print("topic catalog is up to date (111 entries)")
        return 0

    JSON_DOC.write_text(json_text, encoding="utf-8")
    MD_DOC.write_text(md_text, encoding="utf-8")
    print(f"wrote {JSON_DOC.relative_to(REPO)} and {MD_DOC.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
