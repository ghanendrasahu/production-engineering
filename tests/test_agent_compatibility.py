"""Agent compatibility suite tests — report schema, statuses, and offline mode."""

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import agent_compatibility_check as compat  # noqa: E402


@pytest.fixture(scope="module")
def report():
    return compat.build_report(commit="0" * 40, dirty=False, runtime_tested=set())


def test_report_records_tested_commit_and_scope(report):
    assert report["tested_commit"] == "0" * 40
    assert report["working_tree_dirty"] is False
    assert report["schema_version"] == "1.0"
    assert "offline" in report["mode"]


def test_all_required_agents_present(report):
    ids = [agent["id"] for agent in report["agents"]]
    for required in (
        "opencode",
        "claude-code",
        "codex",
        "cursor",
        "generic-markdown",
    ):
        assert required in ids
    assert len(ids) >= 6


def test_statuses_are_pass_partial_or_manual(report):
    for agent in report["agents"]:
        assert agent["status"] in {"pass", "partial", "manual"}


def test_no_runtime_claim_without_runtime_input(report):
    assert not any(agent["runtime_tested"] for agent in report["agents"])
    native = next(a for a in report["agents"] if a["id"] == "opencode")
    assert native["status"] == "partial"
    assert native["criteria"]["live_runtime_session"] == "manual"
    assert native["tier"] == "STRUCTURAL+BEHAVIORAL"


def test_runtime_flag_changes_status_honestly():
    report = compat.build_report(
        commit="f" * 40, dirty=True, runtime_tested={"opencode"}
    )
    opencode = next(a for a in report["agents"] if a["id"] == "opencode")
    assert opencode["runtime_tested"] is True
    assert opencode["tier"] == "RUNTIME"
    assert opencode["status"] == "pass"
    assert opencode["criteria"]["live_runtime_session"] == "pass"


def test_runtime_flag_on_manual_agent_does_not_claim_discovery():
    """A manual-kind agent has no native discovery.

    Recording a live session for it proves the session ran; it does not prove
    the skill was auto-discovered. The discovery criteria must stay "manual"
    so the report cannot overclaim.
    """
    report = compat.build_report(
        commit="f" * 40, dirty=True, runtime_tested={"copilot"}
    )
    copilot = next(a for a in report["agents"] if a["id"] == "copilot")
    assert copilot["runtime_tested"] is True
    assert copilot["tier"] == "RUNTIME"
    assert copilot["status"] == "pass"
    assert copilot["criteria"]["live_runtime_session"] == "pass"
    for criterion in (
        "skill_loads",
        "skill_discovery",
        "topic_retrieval",
        "workflow_invocation",
    ):
        assert copilot["criteria"][criterion] == "manual", criterion


def test_manual_agent_without_runtime_stays_manual():
    report = compat.build_report(commit="0" * 40, dirty=False, runtime_tested=set())
    for agent in report["agents"]:
        if agent["kind"] == "manual":
            assert agent["status"] == "manual"
            assert agent["tier"] == "MANUAL"
            assert agent["criteria"]["live_runtime_session"] == "manual"


def test_pass_status_never_contradicts_its_criteria(report):
    """A "pass" agent must not still report a discovery criterion as manual."""
    for agent in report["agents"]:
        if agent["status"] != "pass":
            continue
        assert agent["criteria"]["live_runtime_session"] in {"pass", "manual"}
        if agent["kind"] == "manual":
            # Manual-kind agents keep discovery criteria at "manual" by design;
            # they are allowed to pass on the live-session criterion alone.
            continue
        for criterion in ("skill_loads", "skill_discovery", "topic_retrieval"):
            assert agent["criteria"][criterion] == "pass", (
                f"{agent['id']} passes but {criterion} is {agent['criteria'][criterion]}"
            )


def test_every_agent_covers_the_required_criteria(report):
    required = {
        "skill_loads",
        "skill_discovery",
        "topic_retrieval",
        "workflow_invocation",
        "decision_framework",
        "no_unsafe_or_invented_operational_claim",
        "no_secret_handling",
        "no_runtime_dependency_for_core_markdown",
        "live_runtime_session",
    }
    for agent in report["agents"]:
        assert set(agent["criteria"]) == required


def test_structural_and_behavioral_checks_pass(report):
    failures = [
        check["id"]
        for agent in report["agents"]
        for check in agent["checks"]
        if check["status"] == "fail"
    ]
    assert not failures, f"failing checks: {sorted(set(failures))}"


def test_manual_agents_do_not_claim_discovery(report):
    for agent in report["agents"]:
        if agent["kind"] == "manual":
            assert agent["status"] == "manual"
            assert agent["criteria"]["skill_discovery"] == "manual"


def test_retrieval_finds_expected_topics():
    cases = {
        "rate limiting": 1,
        "idempotency": 14,
        "dead letter queue": 20,
        "p99 latency": 93,
        "postmortem": 111,
    }
    for query, expected in cases.items():
        assert expected in compat.retrieve(query), query


def test_markdown_report_mentions_commit_and_limitations(report):
    text = compat.render_markdown(report)
    assert report["tested_commit"] in text
    assert "pass" in text and "partial" in text and "manual" in text
    # The script never runs a session itself; it records one only when the
    # caller passes --runtime-tested. The limitation must say so, and the
    # regenerate command must show the flags.
    assert "does not execute a live agent/model session itself" in text
    assert "--runtime-tested" in text


def test_cli_writes_json_and_markdown(tmp_path, monkeypatch):
    json_path = tmp_path / "report.json"
    md_path = tmp_path / "report.md"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "agent_compatibility_check.py",
            "--json",
            str(json_path),
            "--markdown",
            str(md_path),
            "--commit",
            "abc123",
            "--check",
        ],
    )
    assert compat.main() == 0
    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert data["tested_commit"] == "abc123"
    assert md_path.read_text(encoding="utf-8").startswith("# Agent Compatibility")


def test_unknown_runtime_agent_is_rejected(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["agent_compatibility_check.py", "--runtime-tested", "not-a-real-agent"],
    )
    with pytest.raises(SystemExit):
        compat.main()
