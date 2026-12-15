# Supported Agents

The core knowledge is agent-agnostic Markdown — usable by **no agent at all**.
Agent integrations are **optional** conveniences. This page states exactly what
has been verified, so you can judge confidence yourself.

## Verification Levels

| Level | Meaning |
|---|---|
| **pass** | The applicable offline contract passed, and either no runtime integration is required (generic Markdown baseline) or a live agent session was recorded in the current report. |
| **partial** | Offline structural + behavioral checks passed, but a live agent session was **not** recorded in the current report. |
| **manual** | No native discovery; the agent works by pasting Markdown into context. Not runtime-tested. |

The suite never claims runtime support it did not test. A report only records a
runtime session when it was explicitly passed to the script. An agent with no
native skill discovery keeps its discovery criteria as `manual` even when a
live session is recorded, so a `RUNTIME` tier there means "a session was run",
not "the skill was auto-discovered".

## Compatibility Matrix

Statuses below reflect the offline suite plus any recorded live sessions. The
generated [agent test results](agent-test-results.md) record the exact tested
commit, per-criterion results, and known limitations.

| Agent | Discovery | Verification | Notes |
|---|---|---|---|
| **OpenCode** | `.agents/skills/` (project) or `~/.config/opencode/skills` (user) | **pass** — live OpenCode session recorded 2026-12-14; offline contract passes | Skill ID `production-engineering`; invoke with `@production-engineering` |
| **Claude Code** | `~/.claude/skills/` or `.claude/skills/` | **partial** — layout-compatible; live session not recorded (local CLI reports no credit) | Copy the skill directory; directory name must equal skill ID |
| **Codex CLI** | `.agents/skills/` convention when supported | **pass** — live Codex CLI session recorded 2026-12-14; offline contract passes | Point the agent at the checkout or copy the skill into its skills path |
| **Cursor** | none | **manual** | Paste topic Markdown into project rules or chat context |
| **Generic Markdown agent** | filesystem | **pass** | Reads plain Markdown; no agent-specific integration |
| **GitHub Copilot Chat** | none | **pass** — live Copilot CLI session verified 2026-12-14; chat/PR context still uses pasted docs | Reference docs in chat/PR context; no native skill discovery |

Other agents may work through manual context injection. They are not listed as
supported until someone runs the manual checks and reports the result.

## What "Verified" Means Here

The offline suite checks:

- skill root and `SKILL.md` manifest (name, description size, frontmatter);
- 111 topics, numbering, section structure, index consistency;
- deterministic topic retrieval for representative queries;
- workflow discoverability and decision-framework presence;
- safety guardrails (no credential handling, no overclaim language);
- no non-Markdown runtime dependency for the core knowledge;
- install documentation for OpenCode, Claude Code, and `.agents/skills` readers.

It does **not** prove that your agent's loader discovers the skill, or that a
model will follow the decision framework. Those require a live session. See
[agent-test-results.md](agent-test-results.md) for the manual verification steps.

## How Skills Are Structured Here (porting guide)

- `SKILL.md` at the skill root carries `name` + `description` — the discovery contract.
- Skill ID = directory name (`production-engineering`), stable forever.
- Topic docs are self-contained Markdown with YAML frontmatter — paste any one alone into a context.
- Relative links assume repo layout; if you flatten the tree, prefer pasting whole topic files over leaf references.

## Known Limitations

- Skills cannot execute code or enforce behavior at runtime; the value is retrieval-time judgment.
- OpenCode, Codex CLI, and GitHub Copilot CLI have recorded live sessions in the current published report. Claude Code and Cursor do **not**: Claude Code's local CLI reports no credit, and Cursor is not installed on the recording machine. Anything beyond **partial** is unverified until you run a session yourself.
- Cursor, Copilot Chat, and web chat require manual context injection — they have no native skill discovery.
- Agent behavior varies by model/version — the same skill can yield different quality across versions; report yours.
- A generated report is a point-in-time artifact; re-run the suite after changing the skill.

## Install Notes Per Agent

See [installation.md](installation.md) for commands. Nothing in this repo modifies
your global agent configuration automatically — copying or registering is **your**
step, deliberately.

To report a verified agent session, open an issue with the agent name/version,
the prompts you used, a short output summary, and the commit SHA. We will update
the matrix only when the evidence is reproducible.
