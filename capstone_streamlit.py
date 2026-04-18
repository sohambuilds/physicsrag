"""
Physics Study Buddy - Streamlit UI
Run: streamlit run capstone_streamlit.py
"""

import os
import re
import uuid
import streamlit as st

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin")


def _normalize_latex(text: str) -> str:
    """Convert \\(..\\) and \\[..\\] to $..$ / $$..$$ so Streamlit/KaTeX renders math.

    gpt-oss-120b often emits LaTeX with \\(...\\) inline and \\[...\\] display
    delimiters, which Streamlit's markdown renderer shows as raw text. KaTeX in
    Streamlit only picks up $...$ / $$...$$, so we convert before rendering.
    """
    if not text:
        return text
    text = re.sub(r"\\\[(.+?)\\\]", r"$$\1$$", text, flags=re.DOTALL)
    text = re.sub(r"\\\((.+?)\\\)", r"$\1$", text, flags=re.DOTALL)
    return text

st.set_page_config(
    page_title="Physics Study Buddy",
    page_icon="⚛",
    layout="wide",
)

from knowledge_base import TOPICS as ALL_TOPICS


@st.cache_resource
def load_agent():
    """Load the LangGraph agent, embedder, ChromaDB, and LLM once."""
    from agent import app, collection, embedder, client  # noqa: F401
    return app


# ---------------------------------------------------------------------------
# Session state helpers
# ---------------------------------------------------------------------------
def init_session():
    for key, default in [
        ("messages", []),
        ("user_id", None),
        ("user_name_display", None),
        ("thread_id", None),
        ("profile", {}),
        ("is_admin", False),
    ]:
        if key not in st.session_state:
            st.session_state[key] = default


def new_conversation():
    """Reset chat messages and generate a fresh thread; keep the user logged in."""
    from user_memory import bump_session, load_profile, save_profile
    st.session_state.messages = []
    st.session_state.thread_id = f"{st.session_state.user_id}-{uuid.uuid4().hex[:8]}"
    # Bump session counter in profile
    profile = load_profile(st.session_state.user_id)
    profile = bump_session(profile)
    save_profile(profile)
    st.session_state.profile = profile


def logout():
    for key in ("user_id", "user_name_display", "thread_id", "messages", "profile"):
        st.session_state[key] = None if key != "messages" else []
    st.session_state.profile = {}
    st.session_state.is_admin = False


# ---------------------------------------------------------------------------
# Login screen
# ---------------------------------------------------------------------------
def render_login():
    col_l, col_m, col_r = st.columns([1, 2, 1])
    with col_m:
        st.markdown("## ⚛ Physics Study Buddy")
        st.markdown("*Your personalised B.Tech Physics tutor — powered by AI*")
        st.divider()
        with st.form("login_form"):
            name_input = st.text_input(
                "Enter your name to get started",
                placeholder="e.g. Soham",
                max_chars=40,
            )
            submitted = st.form_submit_button("Start Learning →", use_container_width=True)
        if submitted:
            name = name_input.strip()
            if not name:
                st.warning("Please enter your name.")
                return
            user_id = name.lower().replace(" ", "_")
            from user_memory import bump_session, load_profile, save_profile
            profile = load_profile(user_id)
            profile["name"] = name          # preserve display capitalisation
            profile = bump_session(profile)
            save_profile(profile)
            st.session_state.user_id = user_id
            st.session_state.user_name_display = name
            st.session_state.thread_id = f"{user_id}-{uuid.uuid4().hex[:8]}"
            st.session_state.profile = profile
            st.session_state.messages = []
            st.rerun()

        # --- Admin login (evaluator / tester view) ---
        with st.expander("🔧 Admin / Evaluator login"):
            with st.form("admin_login_form"):
                pwd = st.text_input("Admin password", type="password")
                admin_submitted = st.form_submit_button(
                    "Enter admin view →", use_container_width=True
                )
            if admin_submitted:
                if pwd == ADMIN_PASSWORD:
                    st.session_state.is_admin = True
                    st.session_state.user_id = "__admin__"
                    st.session_state.user_name_display = "Admin"
                    st.rerun()
                else:
                    st.error("Incorrect password.")


# ---------------------------------------------------------------------------
# Sidebar with live profile stats
# ---------------------------------------------------------------------------
def render_sidebar():
    from user_memory import (
        load_profile, suggest_next_topic,
        get_topic_mastery, get_overall_mastery,
    )
    # Reload profile from disk so sidebar stats stay current
    profile = load_profile(st.session_state.user_id)
    st.session_state.profile = profile

    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.user_name_display}")
        sessions = profile.get("sessions", 0)
        total_q = profile.get("total_questions", 0)
        pattern = profile.get("learning_pattern", "unknown")
        streak = profile.get("streak_days", 0)
        longest = profile.get("longest_streak", 0)

        st.caption(
            f"Sessions: **{sessions}** · Questions: **{total_q}** · "
            f"Style: **{pattern}**"
        )

        # --- Streak badge ---
        if streak >= 2:
            st.markdown(
                f"🔥 **{streak}-day streak** "
                f"(best: {longest} days)"
            )

        # --- Overall mastery bar ---
        overall = get_overall_mastery(profile)
        if overall > 0:
            st.markdown(f"**Overall mastery:** {overall*100:.0f}%")
            st.progress(min(max(overall, 0.0), 1.0))

        # --- Difficulty mix ---
        diff_counts = profile.get("difficulty_counts", {})
        total_d = sum(diff_counts.values())
        if total_d >= 3:
            basic = diff_counts.get("basic", 0)
            inter = diff_counts.get("intermediate", 0)
            adv = diff_counts.get("advanced", 0)
            st.caption(
                f"Depth: basic {basic} · intermediate {inter} · advanced {adv}"
            )

        st.divider()

        # --- Topics coverage with mastery bars ---
        st.subheader("📚 Topics Mastery")
        topics_studied = profile.get("topics_studied", {})
        for topic in ALL_TOPICS:
            count = topics_studied.get(topic, 0)
            mastery = get_topic_mastery(profile, topic)
            short = topic.split(" — ")[0].split(" and ")[0][:28]
            if count == 0:
                st.markdown(f"◻ {short}")
            else:
                if mastery >= 0.85:
                    icon = "✅"
                elif mastery >= 0.6:
                    icon = "🔵"
                else:
                    icon = "🔴"
                st.markdown(f"{icon} {short}  ·  `{mastery:.2f}` ({count}×)")
                st.progress(min(max(mastery, 0.0), 1.0))

        st.divider()

        # --- Strengths & weak spots ---
        strong = profile.get("strong_topics", [])
        weak = profile.get("weak_topics", [])
        if strong:
            st.subheader("💪 Strong Areas")
            for t in strong:
                st.markdown(f"  ✅ {t}")
        if weak:
            st.subheader("⚠️ Needs Practice")
            for t in weak:
                m = get_topic_mastery(profile, t)
                st.markdown(f"  🔴 {t} ({m:.2f})")

        # --- Next topic suggestion ---
        suggestion = suggest_next_topic(profile, ALL_TOPICS)
        if suggestion:
            st.divider()
            st.info(f"📖 **Study next:** {suggestion}")

        st.divider()
        st.subheader("⚛ About")
        st.markdown(
            "**Domain:** B.Tech Physics\n\n"
            "**Powered by:** Groq · LangGraph · ChromaDB · Streamlit"
        )
        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            if st.button("New Chat", use_container_width=True):
                new_conversation()
                st.rerun()
        with col2:
            if st.button("Log Out", use_container_width=True):
                logout()
                st.rerun()

        st.caption(f"Thread: `{(st.session_state.thread_id or '')[-12:]}…`")


# ---------------------------------------------------------------------------
# Main chat interface
# ---------------------------------------------------------------------------
def render_chat(agent_app):
    from user_memory import is_struggling, load_profile

    st.title("⚛ Physics Study Buddy")
    st.caption(
        f"Hello, **{st.session_state.user_name_display}**! "
        "Ask any B.Tech Physics question. I answer only from my knowledge base — "
        "I'll tell you clearly if I don't know something."
    )

    # --- Struggle banner: show if student is stuck on a recent topic ---
    profile = load_profile(st.session_state.user_id)
    recent = profile.get("recent_questions", [])
    recent_topic = next(
        (e.get("topic") for e in reversed(recent) if isinstance(e, dict) and e.get("topic")),
        None,
    )
    if recent_topic and is_struggling(profile, recent_topic):
        st.warning(
            f"📣 You've been working on **{recent_topic}** for a bit — "
            "I'll slow down and use worked examples. Tell me which step is unclear."
        )

    # Display previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(_normalize_latex(msg["content"]))

    # Chat input
    if user_input := st.chat_input("Ask a physics question…"):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                from agent import CapstoneState

                config = {"configurable": {"thread_id": st.session_state.thread_id}}
                initial_state: CapstoneState = {
                    "question": user_input,
                    "messages": st.session_state.messages[:-1],
                    "route": "",
                    "retrieved": "",
                    "sources": [],
                    "tool_result": "",
                    "answer": "",
                    "faithfulness": 1.0,
                    "eval_retries": 0,
                    "user_name": "",
                    "user_id": st.session_state.user_id,
                    "user_profile": {},
                }
                result = agent_app.invoke(initial_state, config=config)

            answer = result.get("answer", "Sorry, I could not generate a response.")
            answer = _normalize_latex(answer)
            st.markdown(answer)

            route = result.get("route", "—")
            faith = result.get("faithfulness", 1.0)
            sources = result.get("sources", [])
            with st.expander("Details", expanded=False):
                st.markdown(f"**Route:** `{route}`")
                st.markdown(f"**Faithfulness:** `{faith:.2f}`")
                if sources:
                    st.markdown("**Sources:**")
                    for s in sources:
                        st.markdown(f"  - {s}")

        st.session_state.messages.append({"role": "assistant", "content": answer})


# ---------------------------------------------------------------------------
# Admin view — evaluator / tester dashboard
# ---------------------------------------------------------------------------
def render_admin():
    from user_memory import (
        list_all_profiles, get_topic_mastery, get_overall_mastery,
    )
    from knowledge_base import DOCUMENTS

    st.title("🔧 Admin Dashboard")
    st.caption(
        "Evaluator view — live visibility into users, agent traces, and the knowledge base."
    )

    top_l, top_r = st.columns([3, 1])
    with top_l:
        if st.button("🔄 Refresh", use_container_width=False):
            st.rerun()
    with top_r:
        if st.button("Log Out", use_container_width=True):
            logout()
            st.rerun()

    profiles = list_all_profiles()
    # Import here so we get the live list each rerun
    from agent import AGENT_TRACES

    tab_overview, tab_users, tab_activity, tab_traces, tab_kb = st.tabs(
        ["Overview", "Users", "Activity Feed", "Live Traces", "Knowledge Base"]
    )

    # --- Overview ----------------------------------------------------------
    with tab_overview:
        total_users = len(profiles)
        total_questions = sum(p.get("total_questions", 0) for p in profiles)
        total_sessions = sum(p.get("sessions", 0) for p in profiles)
        overall_scores = [
            get_overall_mastery(p) for p in profiles
            if get_overall_mastery(p) > 0
        ]
        avg_mastery = (
            sum(overall_scores) / len(overall_scores) if overall_scores else 0.0
        )

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Users", total_users)
        c2.metric("Sessions", total_sessions)
        c3.metric("Questions asked", total_questions)
        c4.metric("Avg mastery", f"{avg_mastery*100:.0f}%")

        st.divider()
        st.subheader("Traces (this server lifetime)")
        st.caption(
            f"{len(AGENT_TRACES)} traces buffered "
            f"(capped at {__import__('agent').MAX_TRACES})."
        )

        if AGENT_TRACES:
            routes: dict[str, int] = {}
            difficulties: dict[str, int] = {}
            faith_sum = 0.0
            retries_sum = 0
            for t in AGENT_TRACES:
                routes[t["route"]] = routes.get(t["route"], 0) + 1
                difficulties[t["difficulty"]] = difficulties.get(t["difficulty"], 0) + 1
                faith_sum += t["faithfulness"]
                retries_sum += t["eval_retries"]
            avg_faith = faith_sum / len(AGENT_TRACES)

            m1, m2, m3 = st.columns(3)
            m1.metric("Avg faithfulness", f"{avg_faith:.2f}")
            m2.metric("Total retries", retries_sum)
            m3.metric(
                "Struggle flags",
                sum(1 for t in AGENT_TRACES if t.get("struggling")),
            )

            st.markdown("**Route distribution**")
            st.write(routes)
            st.markdown("**Difficulty distribution**")
            st.write(difficulties)

    # --- Users -------------------------------------------------------------
    with tab_users:
        if not profiles:
            st.info("No user profiles yet.")
        else:
            summary_rows = []
            for p in profiles:
                summary_rows.append({
                    "user_id": p.get("user_id", ""),
                    "name": p.get("name", ""),
                    "sessions": p.get("sessions", 0),
                    "questions": p.get("total_questions", 0),
                    "style": p.get("learning_pattern", "unknown"),
                    "streak": p.get("streak_days", 0),
                    "overall_mastery": round(get_overall_mastery(p), 3),
                    "weak": len(p.get("weak_topics", [])),
                    "strong": len(p.get("strong_topics", [])),
                    "last_seen": p.get("last_seen", ""),
                })
            st.dataframe(summary_rows, use_container_width=True, hide_index=True)

            st.divider()
            st.subheader("User detail")
            user_ids = [p.get("user_id", "") for p in profiles]
            choice = st.selectbox("Pick a user", user_ids)
            picked = next((p for p in profiles if p.get("user_id") == choice), None)
            if picked:
                left, right = st.columns([1, 1])
                with left:
                    st.markdown(f"**Name:** {picked.get('name', '—')}")
                    st.markdown(f"**Sessions:** {picked.get('sessions', 0)}")
                    st.markdown(f"**Questions:** {picked.get('total_questions', 0)}")
                    st.markdown(
                        f"**Streak:** {picked.get('streak_days', 0)} "
                        f"(best {picked.get('longest_streak', 0)})"
                    )
                    st.markdown(f"**Style:** {picked.get('learning_pattern', 'unknown')}")
                    st.markdown(f"**First seen:** {picked.get('first_seen', '—')}")
                    st.markdown(f"**Last seen:** {picked.get('last_seen', '—')}")

                    diff = picked.get("difficulty_counts", {})
                    if sum(diff.values()):
                        st.markdown(
                            f"**Difficulty mix:** basic {diff.get('basic',0)} · "
                            f"intermediate {diff.get('intermediate',0)} · "
                            f"advanced {diff.get('advanced',0)}"
                        )

                with right:
                    st.markdown("**Per-topic mastery**")
                    for topic in ALL_TOPICS:
                        count = picked.get("topics_studied", {}).get(topic, 0)
                        mastery = get_topic_mastery(picked, topic)
                        if count == 0:
                            st.markdown(f"◻ {topic} — not studied")
                            continue
                        st.markdown(f"**{topic}** · `{mastery:.2f}` ({count}×)")
                        st.progress(min(max(mastery, 0.0), 1.0))

                st.divider()
                st.markdown("**Recent questions (last 20, newest first)**")
                recent = list(picked.get("recent_questions", []))
                if not recent:
                    st.caption("No questions recorded.")
                else:
                    rows = []
                    for e in reversed(recent):
                        if not isinstance(e, dict):
                            continue
                        rows.append({
                            "ts": e.get("ts", ""),
                            "topic": e.get("topic", ""),
                            "difficulty": e.get("difficulty", ""),
                            "faith": e.get("faithfulness", ""),
                            "question": e.get("question", ""),
                        })
                    st.dataframe(rows, use_container_width=True, hide_index=True)

                with st.expander("Raw profile JSON"):
                    st.json(picked)

    # --- Activity feed (across ALL users, from saved profiles) ------------
    with tab_activity:
        st.caption(
            "All recent questions across all users — drawn from persisted profiles, "
            "so it survives server restarts."
        )
        feed = []
        for p in profiles:
            uid = p.get("user_id", "")
            name = p.get("name", "")
            for e in p.get("recent_questions", []):
                if not isinstance(e, dict):
                    continue
                feed.append({
                    "ts": e.get("ts", ""),
                    "user_id": uid,
                    "name": name,
                    "topic": e.get("topic", ""),
                    "difficulty": e.get("difficulty", ""),
                    "faith": e.get("faithfulness", ""),
                    "question": e.get("question", ""),
                })
        feed.sort(key=lambda r: r["ts"], reverse=True)
        if not feed:
            st.info("No activity yet.")
        else:
            st.dataframe(feed[:100], use_container_width=True, hide_index=True)

    # --- Live traces (in-memory ring buffer from agent.py) -----------------
    with tab_traces:
        st.caption(
            "Live trace of every agent invocation since server start — route, "
            "retrieved sources, faithfulness, eval retries, struggle flag, and "
            "answer preview. Cleared on restart."
        )
        if not AGENT_TRACES:
            st.info("No agent invocations yet this session.")
        else:
            for t in reversed(AGENT_TRACES[-50:]):
                title = (
                    f"[{t['ts']}] {t['user_name'] or t['user_id']} · "
                    f"route={t['route']} · faith={t['faithfulness']:.2f} · "
                    f"diff={t['difficulty']}"
                    + ("  ⚠️ struggling" if t.get("struggling") else "")
                )
                with st.expander(title):
                    st.markdown(f"**Q:** {t['question']}")
                    if t.get("sources"):
                        st.markdown(
                            "**Sources:** " + ", ".join(t["sources"])
                        )
                    st.markdown(f"**Eval retries:** {t['eval_retries']}")
                    st.markdown(
                        f"**Answer preview:**\n\n{t['answer_preview']}"
                    )

    # --- Knowledge base viewer --------------------------------------------
    with tab_kb:
        st.caption(
            f"{len(DOCUMENTS)} documents in the ChromaDB collection. "
            "Each doc covers one concept, 100–500 words."
        )
        for doc in DOCUMENTS:
            with st.expander(f"{doc['id']} — {doc['topic']}"):
                st.write(doc["text"])


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main():
    init_session()

    # Admin takes precedence
    if st.session_state.is_admin:
        render_admin()
        return

    # Gate: show login if not authenticated
    if not st.session_state.user_id:
        render_login()
        return

    render_sidebar()
    agent_app = load_agent()
    render_chat(agent_app)


if __name__ == "__main__":
    main()
