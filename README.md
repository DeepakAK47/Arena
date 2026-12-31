# 🤖 Arena — AI Chatbot

Arena is a stateful AI chatbot built with **LangGraph**, **Groq (Llama / GPT-OSS)**, **SQLite Persistence**, and a **Streamlit UI**. It supports streaming responses, multi-threaded conversations, and persistent chat history across restarts.

---

## 📅 Development Log

### Day 1: Requirements & Feature Checklist
- Explored project requirements for an agentic AI chatbot.
- Created a checklist of core features:
  - LLM integration
  - State management with LangGraph
  - Conversation persistence
  - Streaming responses
  - Multi-thread chat UI

### Day 2: Groq API & LLM Setup
- Configured the Groq API key via `.env`.
- Tested `ChatGroq` with various prompts.
- Selected `openai/gpt-oss-120b` for balanced speed and reasoning.

### Day 3 & 4: Persistence Implementation
- Implemented LangGraph state using `TypedDict`, `Annotated`, and `add_messages` reducer.
- Added `InMemorySaver` checkpointer to persist conversation state per `thread_id`.
- Built reusable `chat()` and `get_history()` backend functions.

### Day 5: Streaming & UI
- Switched from `graph.invoke()` to `graph.stream(stream_mode="messages")` for token-by-token output.
- Built the Streamlit UI with:
  - Sidebar with Pinned and Recent chat threads
  - New chat creation with unique `thread_id`
  - Streaming assistant replies via `st.write_stream()`
  - Custom CSS styling and auto-renaming of new chats

### Day 6: Permanent Database Persistence
- Replaced `InMemorySaver` with `SqliteSaver` (`arena_checkpoints.db`).
- Added `retrieve_all_threads()` to load saved thread IDs from SQLite on startup.
- Fixed data loss on page refresh by rebuilding the sidebar from the database.

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Agent Framework | LangGraph |
| LLM Provider | Groq (`openai/gpt-oss-120b`) |
| LLM SDK | `langchain-groq` |
| Persistence | SQLite (`langgraph-checkpoint-sqlite`) |
| Frontend | Streamlit |
| Environment | `python-dotenv` |

---

## 📂 Project Structure

```text
Arena/
├── app.py                   # Entry point
├── UI.py                    # Streamlit UI & sidebar thread management
├── chatbot_backend.py       # LangGraph state, LLM node, SQLite checkpointer, chat/history helpers
├── experiment.ipynb         # Early experiments
├── .env                     # API keys (not committed)
├── .gitignore
├── arena_checkpoints.db     # SQLite persistence database (generated at runtime)
└── README.md