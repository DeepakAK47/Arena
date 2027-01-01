import os
import sqlite3
from dotenv import load_dotenv
from typing_extensions import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver

load_dotenv()

# Enable LangSmith tracing for LangGraph and Groq model calls.
langsmith_tracing = os.getenv("LANGSMITH_TRACING", "").lower() in {"1", "true", "yes", "on"}
if langsmith_tracing:
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ.setdefault("LANGSMITH_PROJECT", "Arena")

# 1. Define State
class ChatState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]

# 2. Initialize LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

# 3. Define Node
def chatbot_node(state: ChatState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

# 4. Build Graph
builder = StateGraph(ChatState)
builder.add_node("chatbot", chatbot_node)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

# 5. Compile with SQLite Persistence
conn = sqlite3.connect("arena_checkpoints.db", check_same_thread=False)
checkpointer = SqliteSaver(conn)
graph = builder.compile(checkpointer=checkpointer)

# 6. Stream chat response for a specific thread
def chat(user_input: str, thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    for msg_chunk, metadata in graph.stream(
        {"messages": [HumanMessage(content=user_input)]},
        config=config,
        stream_mode="messages"
    ):
        if msg_chunk.content:
            yield msg_chunk.content

# 7. Fetch saved conversation history for a thread
def get_history(thread_id: str) -> list[AnyMessage]:
    config = {"configurable": {"thread_id": thread_id}}
    state = graph.get_state(config)
    if not state or not state.values:
        return []
    return state.values.get("messages", [])

# 8. Retrieve all saved thread_ids from SQLite
def retrieve_all_threads() -> list[str]:
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT thread_id FROM checkpoints")
    rows = cursor.fetchall()
    return [row[0] for row in rows if row[0] is not None]