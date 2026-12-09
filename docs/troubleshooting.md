# Troubleshooting

Practical failures you may hit — and their fixes.

## Installation & Setup

**OpenCode doesn't show the skill.**
- Confirm the skill is at `.agents/skills/production-engineering/SKILL.md` relative to your project root (project source), or `~/.config/opencode/skills/production-engineering/SKILL.md` (user-global).
- `SKILL.md` must contain `name:` and `description:` in frontmatter; `description` must be non-empty. Do not set `autoinvoke: false`.
- Skills are watched — no restart needed; if it still doesn't appear, run `opencode /reload` and re-check.

**Claude Code doesn't load it.**
- Path must be `~/.claude/skills/production-engineering/SKILL.md` (user) or `.claude/skills/production-engineering/SKILL.md` (project). Directory name == skill ID.

**Cursor / web chat doesn't discover the skill.**
- Expected: there is no native discovery path in this repository's tested configuration. Paste the topic Markdown into context. See [supported-agents.md](supported-agents.md).

**The repository must work offline.**
- It does: the core is Markdown. Only optional example tests install packages, and the external-link workflow uses the network. `python scripts/search_topics.py` and catalog generation run fully offline.

## Catalog and Generated Files

**`generate_topic_catalog.py --check` fails.**
A topic changed but the catalog did not. Regenerate and commit both files:

```bash
python scripts/generate_topic_catalog.py
```

**`generate_topic_index.py --check` fails.**
Regenerate the index:

```bash
python scripts/generate_topic_index.py
```

**`scripts/search_topics.py` says the catalog is missing.**
Run `python scripts/generate_topic_catalog.py` first. The CLI intentionally does
not generate on the fly; the committed catalog is the reviewed artifact.

## Validation Failures

**`check_topic_coverage.py` reports missing topics.**
A topic file was renamed, deleted, or renumbered. Restore from git: `git checkout -- .agents/skills/production-engineering/topics/`. Numbering is forever — never renumber; fix the file, not the script.

**`validate_skills.py`: broken link.**
A relative link in any doc points at a moved file. Run `python scripts/generate_topic_index.py` if topic files changed, then re-run the validator; fix the specific path reported.

**`test_all_topics_have_frontmatter` fails with BOM/CRLF.**
Your editor wrote CRLF/BOM. Fix:
```bash
python - <<'EOF'
from pathlib import Path
for p in Path('.').rglob('*.md'):
    raw = p.read_bytes().lstrip(b'\xef\xbb\xbf').replace(b'\r\n', b'\n')
    p.write_bytes(raw)
EOF
```
(or `git add --renormalize .`).

## Agent Compatibility Suite

**`agent_compatibility_check.py` reports `partial`.**
Expected unless a live runtime session was recorded. `partial` means the offline
contract passed but no agent session was run. Record a real session with
`--runtime-tested <agent-id>` only when you actually ran one.

**Retrieval check fails after adding a topic.**
The suite uses deterministic keyword retrieval over titles and summaries. Make
the new topic's title/summary describe the concept plainly, then re-run. Do not
weaken the expected query list to hide a retrieval regression.

**Report says "No live agent/model session was executed".**
That is intentional. The suite never claims runtime support it did not test.

## External Link Check

**The weekly link job fails / shows broken links.**
It is **warn-only** during the first release cycle: `continue-on-error: true` and
`--warn-only`, and it is not a required check. Read the uploaded
`external-link-report` artifact, fix real rot in PRs, and re-run manually with:

```bash
python scripts/check_external_links.py --json /tmp/links.json --markdown /tmp/links.md
```

**A link returns 403/429.**
Reported as `restricted`, not broken. Bot protection is common; do not add it to
the allowlist without a note. Only example/localhost hosts are skipped by design.

## Docker & Examples

**`docker compose up` fails with "port is already allocated".**
Another Postgres on 5432 or RabbitMQ on 5672 is in the way. The examples use uncommon ports (55432/8000/15672) for a reason; check `docker ps`; edit the compose file's host port mapping — don't stop unrelated services you don't own.

**RabbitMQ producer/workers crash-loop.**
Broker starts slower than apps. Compose depends_on uses healthcheck + in-code retry; if you removed either, apps die on first connect. Restore both (see `examples/distributed-systems/`).

**Image pull fails after a digest pin.**
The pinned digest may be unavailable on your architecture or registry mirror. Pull
the tag explicitly and update the digest deliberately; do not silently drop the
pin in a PR.

**AI agent harness fails with tool-not-registered.**
`ToolExecutor` got a tool name with no registered callable. Check the tool registry matches your LLM's generated tool calls — or let it raise: silent skips hide bugs.

## CI Failures on Forks and Mirrors

- Fork PRs get no secrets — fine, none are required for `validate.yml`.
- First run on a fork: workflow permissions are read-only; the required structural
  checks only need `contents: read` and will pass.
- **CodeQL** requires code scanning to be available. A private mirror without
  GitHub Advanced Security cannot run it; the workflow will fail or be skipped.
  This is a documented limitation, not a content failure.
- **Dependency review** requires the dependency graph. Public repositories have
  it by default; a mirror may not.
- **Attestations** in `release.yml` require a supported repository plan. The
  release bundle still has checksums and an SBOM if attestation is unavailable.
- **External link checks are warn-only** and never block merges.

## Asking for Help

Search [Discussions](https://github.com/ghanendrasahu/production-engineering/discussions) first. If it's a bug, file it with the exact command and full output.
