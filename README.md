# Arena

Arena is a Streamlit chat app with a dark, Arena-branded interface. Send a
message through the chat input to receive a response from the Groq-powered
LangGraph chatbot.

## Run the app

Install the app's Python dependencies:

```powershell
python -m pip install streamlit python-dotenv langgraph langchain-core langchain-groq
```

Add your Groq API key to a `.env` file in the project directory:

```text
GROQ_API_KEY=your_groq_api_key
```

Start the app from the project directory:

```powershell
python -m streamlit run app.py
```

## Current interface

- Dark theme with Arena branding and a sidebar.
- Chat messages appear in the main panel, with the message input anchored at
  the bottom.
- Use **New chat** to start a separate conversation. Recent conversations are
  named after their first message and can be reopened from the sidebar.
- Chat history is held in memory for the current browser session and resets
  when that session or the app process ends.

The theme is configured in `.streamlit/config.toml`. The chatbot implementation
and Groq model configuration are in `chatbot_backend.py`. The Streamlit UI is
in `UI.py`; `app.py` is the app entry point.