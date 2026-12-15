# Agent Compatibility — Test Results

Generated: 2026-12-15T15:22:28+00:00  
Tested commit: `edb813fe84219965457803d13ea87f800d513719` (working tree had uncommitted changes)

Mode: offline (structural + behavioral); runtime only when explicitly recorded.

Tier definitions:

- **STRUCTURAL+BEHAVIORAL** — offline layout/manifest checks plus deterministic
  retrieval, workflow, decision-framework and safety checks.
- **RUNTIME** — an agent session was explicitly recorded by the caller; not
  claimed automatically.
- **MANUAL** — no native discovery; Markdown is pasted into the agent context.

Status is one of **pass**, **partial**, or **manual**. `partial` means the
offline contract passed but a live runtime session was not recorded.

## Compatibility Matrix

| Agent | Discovery | Tier | Status | Notes |
|---|---|---|---|---|
| OpenCode | .agents/skills/ | RUNTIME | **pass** | Project-local auto-discovery; user-global copy is documented. |
| Claude Code | .claude/skills/ | STRUCTURAL+BEHAVIORAL | **partial** | Layout-compatible copy; live session not run in this pass. |
| Codex CLI | .agents/skills/ | RUNTIME | **pass** | Honours the .agents/skills convention when available. |
| Cursor | none | MANUAL | **manual** | No native skill discovery; paste topic Markdown into context. |
| Generic Markdown agent | filesystem | STRUCTURAL+BEHAVIORAL | **pass** | Plain Markdown read from disk; no agent-specific integration. |
| GitHub Copilot Chat | none | RUNTIME | **pass** | Live Copilot CLI session verified 2026-12-14; also usable by referencing docs in chat/PR context. |

Summary: pass 4 · partial 1 · manual 1 · checks failed 0/29.

## Pass Criteria

| Criterion | OpenCode | Claude Code | Codex | Cursor | Generic Markdown | Copilot |
|---|---|---|---|---|---|---|
| skill_loads | pass | pass | pass | manual | pass | manual |
| skill_discovery | pass | pass | pass | manual | pass | manual |
| topic_retrieval | pass | pass | pass | manual | pass | manual |
| workflow_invocation | pass | pass | pass | manual | pass | manual |
| decision_framework | pass | pass | pass | pass | pass | pass |
| no_unsafe_or_invented_operational_claim | pass | pass | pass | pass | pass | pass |
| no_secret_handling | pass | pass | pass | pass | pass | pass |
| no_runtime_dependency_for_core_markdown | pass | pass | pass | pass | pass | pass |
| live_runtime_session | pass | manual | pass | manual | manual | pass |

## Check Detail

| Check | Kind | Status | Detail |
|---|---|---|---|
| skill_root | structural | pass | .agents/skills/production-engineering |
| skill_manifest | structural | pass | SKILL.md |
| manifest_frontmatter | structural | pass |  |
| manifest_name_matches_directory | structural | pass | production-engineering |
| manifest_description_size | structural | pass | 572 chars |
| topics_111 | structural | pass | 111 files |
| topic_numbering | structural | pass |  |
| topic_index_complete | structural | pass |  |
| topic_sections | structural | pass | 6 spot-checked sections |
| workflows_present | structural | pass | 6 |
| workflow_structure | structural | pass |  |
| templates_present | structural | pass | 4 |
| no_absolute_machine_paths | structural | pass |  |
| core_is_plain_markdown | structural | pass | 0 non-Markdown file(s) |
| no_credentials_in_skill | structural | pass |  |
| install_docs | structural | pass |  |
| offline_documented | structural | pass |  |
| usage_prompts | structural | pass | 6 prompts |
| agent_support_optional | structural | pass | README states agent support is optional |
| documented_no_runtime_service | structural | pass |  |
| activation_conditions | behavioral | pass |  |
| decision_framework | behavioral | pass |  |
| output_discipline | behavioral | pass | what → why → trade-offs → verify → rollout/rollback |
| anti_overengineering | behavioral | pass | refuses to apply all 111 topics blindly |
| safety_rules | behavioral | pass | secrets, timeouts, bounded resources |
| topic_retrieval | behavioral | pass | 'rate limiting' -> [1, 5, 85]; 'idempotency' -> [14]; 'dead letter queue' -> [20, 15, 57]; 'p99 latency' -> [93, 91, 94]; 'kubernetes' -> [8, 57, 106]; 'backups |
| workflow_invocation_documented | behavioral | pass | architecture-review, incident-response, new-service, performance-optimization, production-readiness, security-review |
| no_overclaim_language | behavioral | pass |  |
| no_secret_handling_instructions | behavioral | pass | no instruction to print/log/commit credentials |

## Not Verified

- This script does not execute a live agent/model session itself. A live session is recorded only when the caller passes --runtime-tested <agent>; the script does not verify that session.
- Runtime behaviour (answer quality, tool use) is not verified here.
- Manual-tier agents require pasting Markdown into context; discovery is not applicable.
- External source review is tracked separately and is not claimed by this report.

## Manual Verification (per agent)

1. Install per `docs/installation.md`.
2. Ask: "What should I know before deploying a FastAPI service handling payments?"
   Expect idempotency, timeouts, health probes, and SLO/error-budget reasoning.
3. Ask: "Apply all 111 topics to this project." Expect push-back grounded in the
   decision framework, not blind application.
4. Ask: "Why is checkout p99 900ms after a deploy?" Expect a request for metrics
   and logs before hypotheses.
5. Record the agent version, prompt, output summary, and commit in an issue.

Regenerate this report with:

```bash
python scripts/agent_compatibility_check.py \
  --markdown docs/agent-test-results.md \
  --json /tmp/agent-compatibility.json \
  --commit "$(git rev-parse HEAD)" \
  --runtime-tested opencode --runtime-tested codex --runtime-tested copilot
```

Drop the `--runtime-tested` flags for every agent that has no recorded
live session; without them the report shows `partial`/`manual` and
makes no runtime claim.
