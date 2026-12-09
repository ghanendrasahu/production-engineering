# Installation

Supported install paths. Pick one — they are not alternatives to install all
three, only to try the skill wherever you work.

> **Offline and agent-neutral:** after cloning, nothing here calls a network
> service, installs a runtime, or requires an account. The knowledge is plain
> Markdown; agent integrations are optional.

## Option A — OpenCode (recommended for this project)

**As a project-local skill** (repo checkout; OpenCode discovers `.agents/skills` from the repo root):

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git
cd production-engineering
# OpenCode sees .agents/skills/production-engineering/ automatically
```

**As a user-global skill** (available in every project — back up any existing `~/.config/opencode/skills/production-engineering` first; the commands below replace it):

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git "$HOME/source/production-engineering"
# Option 1: register as a source root (no copying):
#   add to opencode.jsonc → "skills": ["~/source/production-engineering/.agents/skills"]
# Option 2: copy (overwrites any existing global production-engineering skill):
mkdir -p "$HOME/.config/opencode/skills"
rm -rf "$HOME/.config/opencode/skills/production-engineering"   # only if you intend to replace it
cp -r "$HOME/source/production-engineering/.agents/skills/production-engineering" "$HOME/.config/opencode/skills/"
```

Or register it explicitly in `opencode.jsonc`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["~/source/production-engineering/.agents/skills"]
}
```

The skill ID is `production-engineering`. Invoke with `@production-engineering` or let it auto-activate from its description.

## Option B — Claude Code

Claude Code reads skills from `~/.claude/skills` (user) or `.claude/skills` (project):

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git
mkdir -p ~/.claude/skills/production-engineering
cp -r production-engineering/.agents/skills/production-engineering/. ~/.claude/skills/production-engineering/
```

Then `@production-engineering` in a session, or let auto-activation match on "production", "deploy", "reliability", etc.

## Option C — Codex CLI / other `.agents`-compatible agents

Agents honoring the emerging `.agents/skills/` convention discover the skill directly from a checkout:

```bash
git clone https://github.com/ghanendrasahu/production-engineering.git ~/source/production-engineering
```

or symlink/copy `.agents/skills/production-engineering` into the agent's global skills directory.

## Option D — Cursor, Cline, Windsurf, Copilot Chat, web chat

These agents have no native skill discovery in the tested configuration. Use
manual context injection:

1. Open the relevant topic file under `.agents/skills/production-engineering/topics/`.
2. Paste the topic (or the 2–4 topics you need) into project rules, a chat
   attachment, or the prompt.
3. Include the activation line: "Act as a principal production engineer. Use the
   decision framework in the pasted skill. Classify findings CRITICAL/HIGH/MEDIUM
   and state what to verify."
4. Relative links will not resolve when a single file is pasted; the topic body
   is self-contained, the Further reading list is optional.

## No-clone, read-only usage

Every topic doc is also directly readable at:

```
https://github.com/ghanendrasahu/production-engineering/tree/main/.agents/skills/production-engineering/topics
```

Paste the specific topic into your agent context when you cannot install the skill — but prefer installing: the whole point is agent-driven retrieval.

## What Installation Does Not Do

- It does not modify your global agent configuration automatically.
- It does not install packages for the core knowledge.
- It does not require network access after the clone (example tests and the
  external-link workflow are the only network-dependent paths).
- It does not guarantee runtime discovery; verify with your agent's skill list
  and the manual steps in [agent-test-results.md](agent-test-results.md).
