from pathlib import Path
import uuid
import streamlit as st
from langchain_core.messages import HumanMessage
from chatbot_backend import chat, get_history, retrieve_all_threads


def render_ui():
    st.set_page_config(
        page_title="Arena",
        page_icon=":material/sports_martial_arts:",
        layout="wide",
        initial_sidebar_state="expanded",
    )
 
    # --- Initialize Session State from SQLite ---
    if "threads" not in st.session_state:
        saved_ids = retrieve_all_threads()
        st.session_state.threads = {}
        for tid in saved_ids:
            if tid == "arena-chat-1":
                st.session_state.threads[tid] = {"title": "Arena", "pinned": True}
            else:
                msgs = get_history(tid)
                first_user_msg = next(
                    (m.content for m in msgs if isinstance(m, HumanMessage)),
                    tid
                )
                title = first_user_msg[:25] + ("..." if len(first_user_msg) > 25 else "")
                st.session_state.threads[tid] = {"title": title, "pinned": False}
        if "arena-chat-1" not in st.session_state.threads:
            st.session_state.threads["arena-chat-1"] = {"title": "Arena", "pinned": True}
        st.session_state.active_thread = "arena-chat-1"
        # Load the default chat's saved messages so it is not shown empty
        st.session_state.messages = [
            {
                "role": "user" if isinstance(m, HumanMessage) else "assistant",
                "content": m.content
            }
            for m in get_history("arena-chat-1")
        ]

    # function to switch threads and load their messages
    def switch_thread(thread_id: str):
        st.session_state.active_thread = thread_id
        saved_msgs = get_history(thread_id)
        st.session_state.messages = [
            {
                "role": "user" if isinstance(m, HumanMessage) else "assistant",
                "content": m.content
            }
            for m in saved_msgs
        ]

    def chat_button(tid: str, meta: dict, prefix: str):
        if st.button(
            meta["title"],
            icon=":material/chat_bubble_outline:",
            key=f"{prefix}_{tid}",
            width="stretch",
        ):
            switch_thread(tid)
            st.rerun()

    # Highlight the open chat in the sidebar
    active = st.session_state.active_thread
    css = Path(__file__).with_name("styles.css").read_text(encoding="utf-8")
    st.html(f"<style>{css.replace('__ACTIVE_THREAD__', active)}</style>")

    # --- Sidebar ---
    with st.sidebar:
        st.markdown("### :orange[:material/sports_martial_arts:] Arena")

        if st.button(
            "New chat",
            icon=":material/add_circle:",
            key="arena_new_chat",
            width="stretch",
        ):
            new_id = f"thread-{uuid.uuid4().hex[:6]}"
            st.session_state.threads[new_id] = {
                "title": f"Chat {len(st.session_state.threads) + 1}",
                "pinned": False,
            }
            switch_thread(new_id)
            st.rerun()

        st.caption("Pinned")
        for tid, meta in st.session_state.threads.items():
            if meta.get("pinned"):
                chat_button(tid, meta, "pin")

        st.caption("Recent")
        recent_threads = {
            tid: meta
            for tid, meta in st.session_state.threads.items()
            if not meta.get("pinned")
        }
        if not recent_threads:
            st.caption("Your conversations will appear here")
        else:
            for tid, meta in recent_threads.items():
                chat_button(tid, meta, "rec")

    # --- Main Chat Area ---
    with st.container(key="arena_chat_content"):
        if not st.session_state.messages:
            st.html("<div class='arena-greeting'>How can I help you today?</div>")
        else:
            st.markdown(f"**{st.session_state.threads[st.session_state.active_thread]['title']}**")
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

    # --- Chat Input ---
    prompt = st.chat_input("How can I help you ...", key="arena_chat_input")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        # Keep new messages in the same centered column
        with st.container(key="arena_live_chat"):
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                reply = st.write_stream(chat(prompt, thread_id=st.session_state.active_thread))

        st.session_state.messages.append({"role": "assistant", "content": reply})

        active_meta = st.session_state.threads[st.session_state.active_thread]
        if not active_meta["pinned"] and active_meta["title"].startswith("Chat "):
            active_meta["title"] = prompt[:25] + ("..." if len(prompt) > 25 else "")
        # Redraw so the greeting goes away and the history looks consistent
        st.rerun()