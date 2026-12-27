import os
from dotenv import load_dotenv
from typing_extensions import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

# 1. Define State
class ChatState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


# 2. Initialize LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

# 3. Define chatNode
def chatbot_node(state: ChatState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

# 4. Build Graph
builder = StateGraph(ChatState)
builder.add_node("chatbot", chatbot_node)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

# 5. Compile with Persistence
checkpointer = InMemorySaver()
graph = builder.compile(checkpointer=checkpointer)

# 6. Reusable chat function
def chat(user_input: str, thread_id: str = "arena-chat-1"):
    config = {"configurable": {"thread_id": thread_id}}
    for msg_chunk, metadata in graph.stream(
        {"messages": [HumanMessage(content=user_input)]},
        config=config,
        stream_mode="messages"
    ):
        if msg_chunk.content:
            yield msg_chunk.content