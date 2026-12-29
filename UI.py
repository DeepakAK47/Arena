import uuid
import streamlit as st
from langchain_core.messages import HumanMessage
from chatbot_backend import chat, get_history


def render_ui():
    st.set_page_config(
        page_title="Arena",
        page_icon=":material/sports_martial_arts:",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.html(
        """
        <style>
        .st-key-arena_chat_content,
        .st-key-arena_chat_input {
            max-width: 52rem;
            margin-inline: auto;
        }
        .st-key-arena_new_chat button {
            background: #404247;
            border: 0;
            border-radius: 1.25rem;
        }
        .st-key-arena_current_chat button {
            background: #333333;
            border: 0;
            border-radius: 0.75rem;
        }
        </style>
        """
    )

    # --- Initialize Session State for Threads ---
    if "threads" not in st.session_state:
        # Default first thread
        st.session_state.threads = {
            "arena-chat-1": {"title": "Arena", "pinned": True}
        }
        st.session_state.active_thread = "arena-chat-1"
        st.session_state.messages = []

    # Helper to switch thread and load history from LangGraph
    def switch_thread(thread_id: str):
        st.session_state.active_thread = thread_id
        # Load saved messages from checkpointer
        saved_msgs = get_history(thread_id)
        # Convert LangChain message objects to UI dictionary format
        st.session_state.messages = [
            {
                "role": "user" if isinstance(m, HumanMessage) else "assistant",
                "content": m.content
            }
            for m in saved_msgs
        ]

    # --- Sidebar ---
    with st.sidebar:
        st.markdown("### :blue[:material/sports_martial_arts:] Arena")

        # New Chat Button
        if st.button(
            "New chat",
            icon=":material/add_circle_outline:",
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

        # Pinned Section
        st.caption("Pinned")
        for tid, meta in st.session_state.threads.items():
            if meta.get("pinned"):
                if st.button(
                    meta["title"],
                    icon=":material/chat_bubble_outline:",
                    key=f"pin_{tid}",
                    width="stretch",
                ):
                    switch_thread(tid)
                    st.rerun()

        # Recent Section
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
                if st.button(
                    meta["title"],
                    icon=":material/chat_bubble_outline:",
                    key=f"rec_{tid}",
                    width="stretch",
                ):
                    switch_thread(tid)
                    st.rerun()

    # --- Main Chat Area ---
    with st.container(key="arena_chat_content"):
        st.markdown(f"**{st.session_state.threads[st.session_state.active_thread]['title']}**")

        if not st.session_state.messages:
            st.space("stretch")
            st.markdown("## Welcome to Arena", text_alignment="center")
            st.caption("Start a conversation below.", text_alignment="center")
        else:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

    # --- Chat Input ---
    prompt = st.chat_input("How can I help you ...", key="arena_chat_input")
    if prompt:
        # 1. Append & Display User Message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 2. Stream Assistant Response
        with st.chat_message("assistant"):
            reply = st.write_stream(chat(prompt, thread_id=st.session_state.active_thread))

        # 3. Save Assistant Reply to UI state
        st.session_state.messages.append({"role": "assistant", "content": reply})

        # 4. Auto-rename "Chat X" to first prompt text for better UX (if not pinned)
        active_meta = st.session_state.threads[st.session_state.active_thread]
        if not active_meta["pinned"] and active_meta["title"].startswith("Chat "):
            active_meta["title"] = prompt[:25] + ("..." if len(prompt) > 25 else "")
            st.rerun()