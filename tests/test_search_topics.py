"""Offline topic search CLI tests."""

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import search_topics  # noqa: E402


def run(monkeypatch, capsys, *argv):
    monkeypatch.setattr(sys, "argv", ["search_topics.py", *argv])
    code = search_topics.main()
    return code, capsys.readouterr().out


def test_keyword_search_finds_expected_topic(monkeypatch, capsys):
    code, out = run(monkeypatch, capsys, "rate limit")
    assert code == 0
    assert "Rate Limiting" in out


def test_role_filter_returns_only_that_role(monkeypatch, capsys):
    code, out = run(monkeypatch, capsys, "--role", "sre", "--json", "--limit", "50")
    assert code == 0
    entries = json.loads(out)
    assert entries
    assert all("sre" in entry["roles"] for entry in entries)


def test_category_filter(monkeypatch, capsys):
    code, out = run(
        monkeypatch, capsys, "--category", "J", "--json", "--limit", "50"
    )
    assert code == 0
    entries = json.loads(out)
    assert {entry["id"] for entry in entries} == {109, 110, 111}


def test_no_match_is_not_an_error(monkeypatch, capsys):
    code, out = run(monkeypatch, capsys, "zzzz-no-such-topic")
    assert code == 0
    assert "no matching topics" in out
