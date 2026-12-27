import streamlit as st

from chatbot_backend import chat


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

    with st.sidebar:
        st.markdown("### :blue[:material/sports_martial_arts:] Arena")
        st.button(
            "New chat",
            icon=":material/add_circle_outline:",
            key="arena_new_chat",
            width="stretch",
        )

        st.caption("Pinned")
        st.button(
            "Arena",
            icon=":material/chat_bubble_outline:",
            key="arena_current_chat",
            width="stretch",
        )

        st.caption("Recent")
        st.caption("Your conversations will appear here")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    with st.container(key="arena_chat_content"):
        st.markdown("**Arena**")

        if not st.session_state.messages:
            st.space("stretch")
            st.markdown("## Welcome to Arena", text_alignment="center")
            st.caption("Start a conversation below.", text_alignment="center")
        else:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

    prompt = st.chat_input("Message Arena...", key="arena_chat_input")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply = st.write_stream(chat(prompt))
            st.markdown(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})
