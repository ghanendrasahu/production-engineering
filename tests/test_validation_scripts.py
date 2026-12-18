"""CLI-level tests for the original validation scripts.

These scripts used to run at import time; they now expose main() so the same
checks can be exercised in-process by pytest and measured for coverage.
"""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import check_topic_coverage  # noqa: E402
import generate_topic_index  # noqa: E402
import validate_skills  # noqa: E402
import topic_registry as registry  # noqa: E402


def test_topic_coverage_cli_passes(capsys):
    assert check_topic_coverage.main() == 0
    out = capsys.readouterr().out
    assert f"topics checked: {registry.total()}" in out
    assert "problems: 0" in out


def test_validate_skills_cli_passes(capsys):
    assert validate_skills.main() == 0
    out = capsys.readouterr().out
    assert "problems: 0" in out


def test_topic_index_render_contains_all_topics():
    rendered = generate_topic_index.render()
    assert f"All {registry.total()} topics" in rendered
    assert rendered.count("| [") == registry.total()


def test_topic_index_check_mode(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["generate_topic_index.py", "--check"])
    assert generate_topic_index.main() == 0
    assert "up to date" in capsys.readouterr().out


def test_validate_skills_detects_missing_section(tmp_path, monkeypatch):
    # Point the validator at a disposable skill tree with one broken topic.
    skill = tmp_path / ".agents" / "skills" / "production-engineering"
    topics = skill / "topics"
    topics.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: production-engineering\ndescription: test\n---\n", encoding="utf-8"
    )
    (topics / "001-broken.md").write_text(
        "---\ntopic: 1\ntitle: Broken\ncategory: A\nskill: production-engineering\n---\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(validate_skills, "REPO", tmp_path)
    monkeypatch.setattr(validate_skills, "SKILL", skill)
    monkeypatch.setattr(validate_skills, "TOPICS", topics)
    assert validate_skills.main() == 1
