from pydantic import BaseModel
from typing import Annotated, List, Any
from api.agents.agents import RAGUsedContext
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from api.agents.tools import get_formatted_item_context, get_formatted_reviews_context
from api.agents.agents import MAX_AGENT_CALLS, agent_node, intent_router_node
from api.agents.embeddings import ITEMS_COLLECTION
from api.core.config import config as settings
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from operator import add
from langgraph.checkpoint.postgres import PostgresSaver
import json


class State(BaseModel):
    messages: Annotated[List[Any], add] = []
    question_relevant: bool = False
    iteration: int = 0
    answer: str = ""
    final_answer: bool = False
    references: List[RAGUsedContext] = []
    trace_id: str = ""


### Edges

def tool_router(state: State) -> dict:

    if state.final_answer:
        return "end"
    elif state.iteration >= MAX_AGENT_CALLS:
        return "end"
    elif len(state.messages[-1].tool_calls) > 0:
        return "tools"
    else:
        return "end"


def intent_router_conditional_edges(state: State) -> str:

    if state.question_relevant:
        return "agent_node"
    else:
        return "end"


### Workflow

workflow = StateGraph(State)

tools = [get_formatted_item_context, get_formatted_reviews_context]
tool_node = ToolNode(tools)

workflow.add_node("tool_node", tool_node)
workflow.add_node("agent_node", agent_node)
workflow.add_node("intent_router_node", intent_router_node)

workflow.add_edge(START, "intent_router_node")

workflow.add_conditional_edges(
    "intent_router_node",
    intent_router_conditional_edges,
    {
        "agent_node": "agent_node",
        "end": END
    }
)

workflow.add_conditional_edges(
    "agent_node",
    tool_router,
    {
        "tools": "tool_node",
        "end": END
    }
)

workflow.add_edge("tool_node", "agent_node")


### Agent Execution


def agent_stream_wrapper(question, thread_id, top_k=5):

    def _string_for_sse(string):
        return f"data: {string}\n\n"

    def _process_graph_event(chunk):

        def _is_node_start(chunk):
            return chunk[1].get("type") == "task"

        def _is_node_end(chunk):
            return chunk[0] == "updates"

        def _tool_to_text(tool_call):
            if tool_call.get("name") == "get_formatted_item_context":
                return f"Looking for items: {tool_call.get('args').get('query', '')}."
            elif tool_call.get("name") == "get_formatted_reviews_context":
                return "Fetching user reviews..."

        if _is_node_start(chunk):
            if chunk[1].get("payload", {}).get("name") == "intent_router_node":
                return "Analysing the question..."
            if chunk[1].get("payload", {}).get("name") == "agent_node":
                return "Planning..."
            if chunk[1].get("payload", {}).get("name") == "tool_node":
                message = " ".join([_tool_to_text(tool_call) for tool_call in chunk[1].get('payload', {}).get('input', {}).messages[-1].tool_calls])
                return message
        else:
            return False

    qdrant_client = QdrantClient(url=settings.QDRANT_URL)

    initial_state = {
        "messages": [{"role": "user", "content": question}],
        "iteration": 0
    }
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    with PostgresSaver.from_conn_string(
        settings.POSTGRES_URL
    ) as checkpointer:

        graph = workflow.compile(
            checkpointer=checkpointer
        )

        for chunk in graph.stream(
            initial_state,
            config=config,
            stream_mode=["debug", "values"]
        ):
            processed_chunk = _process_graph_event(chunk)

            if processed_chunk:
                yield _string_for_sse(processed_chunk)

            if chunk[0] == "values":
                result = chunk[1]

    used_context = []

    for item in result.get("references", []):
        points, _ = qdrant_client.scroll(
            collection_name=ITEMS_COLLECTION,
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="parent_asin",
                        match=MatchValue(value=item.get("id"))
                    )
                ]
            ),
            limit=1
        )
        # The model can cite an ID that doesn't exist; skip it and keep the answer.
        if not points:
            continue
        payload = points[0].payload
        image_url = payload.get("image")
        price = payload.get("price")
        if image_url:
            used_context.append(
                {
                    "image_url": image_url,
                    "price": price,
                    "description": item.get("description"),
                    "id": payload.get("parent_asin"),
                    "rating": payload.get("average_rating"),
                    "rating_count": payload.get("rating_number")
                }
            )

    yield _string_for_sse(json.dumps(
        {
            "type": "final_answer",
            "data": {
                "answer": result.get("answer", ""),
                "used_context": used_context,
                "trace_id": result.get("trace_id", "")
            }
        }
    ))