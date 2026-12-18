# Topic catalog UI

The repository includes an optional local Streamlit catalog at `ui/app.py`.
The core library remains plain Markdown and works offline without Streamlit.

## Run locally

From the repository root:

```bash
python -m pip install -r ui/requirements.txt
streamlit run ui/app.py
```

The browser view provides:

- full-text search across topic titles, categories, and summaries;
- category filtering, including the new AI & LLM Systems Engineering category;
- a topic detail reader with the original Markdown structure;
- an **AI-first readiness checklist** for chat/copilot, RAG, agents, AI APIs,
  batch/ML pipelines, plus runtime overlays;
- session-local progress and one-click Markdown checklist download; and
- no network calls, accounts, telemetry, or runtime service dependencies.

The complete checklist is also available as
[`docs/application-readiness-checklist.md`](application-readiness-checklist.md)
and as a reusable review template under
`.agents/skills/production-engineering/templates/`.

The UI reads the topic files and `scripts/topic_registry.py` directly, so the
catalog updates when a topic is added. Run the normal validation commands before
sharing a branch:

```bash
python scripts/check_topic_coverage.py
python scripts/validate_skills.py
python scripts/generate_topic_index.py --check
```
