"""Offline Streamlit catalog for Production Engineering Skills."""

from __future__ import annotations

import re
from pathlib import Path

import streamlit as st

from checklists import PROFILES, checklist_for, markdown_for

ROOT = Path(__file__).resolve().parents[1]
TOPICS_DIR = ROOT / ".agents" / "skills" / "production-engineering" / "topics"
REGISTRY_PATH = ROOT / "scripts" / "topic_registry.py"

st.set_page_config(
    page_title="Production Engineering Skills",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
:root {
  --ink: #17202a;
  --muted: #62717f;
  --line: #dce5e9;
  --paper: #f7faf9;
  --card: #ffffff;
  --accent: #0f766e;
  --accent-soft: #dff4ef;
  --warm: #f4b860;
}
[data-testid="stAppViewContainer"] { background: var(--paper); }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1240px; padding-top: 2.5rem; }
.hero {
  background: linear-gradient(125deg, #12343b 0%, #1d5b5f 58%, #26857b 100%);
  border-radius: 24px; padding: 2.4rem 2.6rem; color: white;
  box-shadow: 0 18px 50px rgba(18, 52, 59, .18); margin-bottom: 1.3rem;
}
.hero h1 { font-size: clamp(2rem, 5vw, 3.7rem); letter-spacing: -.06em; margin: 0 0 .5rem; }
.hero p { max-width: 720px; color: #d9f1ed; font-size: 1.08rem; margin: 0; }
.pill { display: inline-block; background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25); border-radius: 999px; padding: .35rem .75rem; font-size: .8rem; margin-bottom: 1rem; }
.stat { background: var(--card); border: 1px solid var(--line); border-radius: 16px; padding: 1rem 1.1rem; }
.stat strong { display: block; color: var(--ink); font-size: 1.55rem; }
.stat span { color: var(--muted); font-size: .82rem; }
.topic-card { background: var(--card); border: 1px solid var(--line); border-radius: 16px; padding: 1.1rem 1.2rem; min-height: 145px; margin-bottom: .8rem; }
.topic-card h3 { margin: .2rem 0 .45rem; font-size: 1.05rem; color: var(--ink); }
.topic-card p { color: var(--muted); font-size: .88rem; margin: 0; line-height: 1.5; }
.badge { color: var(--accent); background: var(--accent-soft); border-radius: 999px; padding: .22rem .55rem; font-size: .72rem; font-weight: 700; }
.detail { background: var(--card); border: 1px solid var(--line); border-radius: 18px; padding: 1.4rem 1.7rem; }
.detail h1, .detail h2 { color: var(--ink); }
.detail h2 { border-bottom: 1px solid var(--line); padding-bottom: .35rem; margin-top: 1.6rem; }
[data-testid="stSidebar"] { border-right: 1px solid var(--line); }
[data-testid="stSidebar"] h2 { color: var(--ink); }
</style>
""",
    unsafe_allow_html=True,
)


def load_registry() -> tuple[dict[int, str], dict[str, str]]:
    """Read the lightweight registry without importing project code at runtime."""
    text = REGISTRY_PATH.read_text(encoding="utf-8")
    titles = dict(
        (int(n), title)
        for n, title in re.findall(r"^\s+(\d+): \"([^\"]+)\",?$", text, re.MULTILINE)
    )
    categories = dict(
        re.findall(r"^\s+\"([A-K])\": \"([^\"]+)\",?$", text, re.MULTILINE)
    )
    return titles, categories


def load_topics() -> list[dict[str, object]]:
    titles, category_names = load_registry()
    topics = []
    for path in sorted(TOPICS_DIR.glob("[0-9][0-9][0-9]-*.md")):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^topic:\s*(\d+)\s*$", text, re.MULTILINE)
        if not match:
            continue
        number = int(match.group(1))
        category_match = re.search(r"^category:\s*(\S+)\s*$", text, re.MULTILINE)
        category = category_match.group(1) if category_match else "?"
        heading = re.search(r"^#\s+\d+\s+—\s+(.+)$", text, re.MULTILINE)
        summary = re.search(
            r"## 2\. What it is\s*\n\s*(.+?)(?:\n\s*\n|\n## )", text, re.DOTALL
        )
        topics.append(
            {
                "number": number,
                "title": titles.get(number, heading.group(1) if heading else path.stem),
                "category": category,
                "category_name": category_names.get(category, "Unclassified"),
                "summary": " ".join(summary.group(1).split()) if summary else "",
                "path": path,
                "text": text,
            }
        )
    return topics


@st.cache_data(show_spinner=False)
def catalog() -> list[dict[str, object]]:
    return load_topics()


def render_topic(topic: dict[str, object]) -> None:
    st.markdown('<div class="detail">', unsafe_allow_html=True)
    st.markdown(
        f"<span class='badge'>TOPIC {topic['number']:03d} · CATEGORY {topic['category']}</span>",
        unsafe_allow_html=True,
    )
    st.markdown(f"# {topic['title']}")
    st.caption(str(topic["category_name"]))
    st.markdown(str(topic["text"]).split("## 1. Topic name and metadata", 1)[-1])
    st.markdown("</div>", unsafe_allow_html=True)
    st.download_button(
        "Download Markdown",
        data=str(topic["text"]),
        file_name=Path(str(topic["path"])).name,
        mime="text/markdown",
        use_container_width=False,
    )


def render_checklist() -> None:
    """Render an AI-first readiness checklist with session-local progress."""
    ai_profiles = [
        "Chat / Copilot",
        "RAG / Knowledge",
        "Agent / Tool-using",
        "AI API / Feature",
        "Batch / ML Pipeline",
    ]
    other_profiles = [name for name in PROFILES if name not in ai_profiles]
    profile = st.selectbox("Application profile", ai_profiles + other_profiles)
    items = checklist_for(profile)
    checked = {
        item["id"]
        for item in items
        if st.session_state.get(f"checklist_{profile}_{item['id']}", False)
    }
    st.subheader(f"{profile} readiness")
    st.caption("Check an item only when you can attach evidence. This progress is local to the current browser session.")
    progress = len(checked) / len(items) if items else 0
    st.progress(progress, text=f"{len(checked)} of {len(items)} checks complete")
    if profile in ai_profiles:
        st.info("AI-first review: complete this profile plus the universal baseline and the runtime overlay that hosts it.")

    sections = [("Universal baseline", items[: len(items) - len(PROFILES[profile])]), (profile, items[len(items) - len(PROFILES[profile]) :])]
    for section, section_items in sections:
        st.markdown(f"### {section}")
        for item in section_items:
            st.checkbox(
                f"{item['severity']} · {item['text']}",
                key=f"checklist_{profile}_{item['id']}",
                help=f"Evidence: {item['evidence']}",
            )
    checked = {
        item["id"]
        for item in items
        if st.session_state.get(f"checklist_{profile}_{item['id']}", False)
    }
    st.download_button(
        "Download checklist Markdown",
        data=markdown_for(profile, checked),
        file_name=f"{profile.lower().replace(' ', '-').replace('/', '-')}-readiness-checklist.md",
        mime="text/markdown",
        use_container_width=True,
    )


topics = catalog()
category_names = {str(t["category"]): str(t["category_name"]) for t in topics}

st.markdown(
    """
<div class="hero">
  <span class="pill">OFFLINE · OPEN SOURCE · AGENT-READY</span>
  <h1>Production engineering, retrieved with judgment.</h1>
  <p>Browse production-grade patterns, failure modes, verification steps, and operational checklists — from rate limiting to LLM streaming.</p>
</div>
""",
    unsafe_allow_html=True,
)

stats = st.columns(4)
for col, value, label in zip(
    stats,
    [len(topics), len(category_names), "24", "MIT"],
    ["topics", "categories", "sections / topic", "license"],
):
    with col:
        st.markdown(f'<div class="stat"><strong>{value}</strong><span>{label}</span></div>', unsafe_allow_html=True)

st.sidebar.markdown("## Explore the library")
mode = st.sidebar.radio("View", ["Topic library", "Readiness checklist"], label_visibility="collapsed")
if mode == "Readiness checklist":
    st.markdown("# AI application readiness")
    st.caption("A practical evidence checklist for chat apps, RAG, agents, AI APIs, and model pipelines.")
    render_checklist()
    st.divider()
    st.caption("Checklist source: docs/application-readiness-checklist.md · progress is not persisted")
    st.stop()

query = st.sidebar.text_input("Search topics", placeholder="e.g. token budget, queues, TLS")
selected_category = st.sidebar.selectbox(
    "Category", ["All categories"] + sorted(category_names, key=lambda c: (c != "K", c))
)
if selected_category != "All categories":
    st.sidebar.caption(category_names[selected_category])
st.sidebar.divider()
st.sidebar.caption("Topics 1–111 are the frozen original scope. Topics 112+ are append-only extensions.")

query_terms = [term.lower() for term in query.split() if term.strip()]
filtered = [
    t
    for t in topics
    if (selected_category == "All categories" or t["category"] == selected_category)
    and all(term in f"{t['title']} {t['summary']} {t['category_name']}".lower() for term in query_terms)
]

left, right = st.columns([1.35, 1], gap="large")
with left:
    st.subheader(f"{len(filtered)} topics")
    st.caption("Search by title, category, or the problem each pattern solves.")
    if not filtered:
        st.info("No topics match those filters. Try a shorter search.")
    else:
        for topic in filtered:
            st.markdown(
                f"<div class='topic-card'><span class='badge'>{int(topic['number']):03d} · {topic['category']}</span>"
                f"<h3>{topic['title']}</h3><p>{topic['summary']}</p></div>",
                unsafe_allow_html=True,
            )

with right:
    st.subheader("Read a topic")
    if filtered:
        choices = {f"{int(t['number']):03d} — {t['title']}": t for t in filtered}
        selected = st.selectbox("Topic", list(choices), label_visibility="collapsed")
        render_topic(choices[selected])
    else:
        st.caption("Select a topic after adjusting the filters.")

st.divider()
st.caption("Production Engineering Skills · plain Markdown first · the UI is an optional local catalog")
