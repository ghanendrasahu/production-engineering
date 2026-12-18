"""Coverage tests for the AI-first application readiness checklist."""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DOC = REPO / "docs" / "application-readiness-checklist.md"


def test_application_checklist_exists_and_has_verdict_rules():
    text = DOC.read_text(encoding="utf-8")
    for phrase in (
        "Universal baseline",
        "Chat / Copilot",
        "RAG / Knowledge",
        "Agent / Tool-using",
        "AI API / Feature",
        "Batch / ML Pipeline",
        "Web / API",
        "Serverless / Function",
        "CRITICAL",
        "DO NOT SHIP",
    ):
        assert phrase in text


def test_ui_checklist_profiles_have_unique_ids():
    import sys

    sys.path.insert(0, str(REPO / "ui"))
    from checklists import BASELINE, PROFILES

    ids = [item["id"] for item in BASELINE]
    for profile, items in PROFILES.items():
        assert items, profile
        ids.extend(item["id"] for item in items)
    assert len(ids) == len(set(ids))
