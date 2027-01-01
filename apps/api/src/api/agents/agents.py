from pydantic import BaseModel, Field
from langsmith import traceable, get_current_run_tree
from langchain_core.messages import SystemMessage, AIMessage

from api.agents.llm import groq_with_fallback
from api.agents.tools import get_formatted_item_context, get_formatted_reviews_context
from api.agents.utils.prompt_management import prompt_template_config
from api.core.config import config


### QnA Agent Response Model

class RAGUsedContext(BaseModel):
    id: str = Field(description="ID of the item used to answer the question")
    description: str = Field(description="Product name, at most 6 words")

class FinalResponse(BaseModel):
    answer: str = Field(description="Answer to the question.")
    references: list[RAGUsedContext] = Field(description="List of items used to answer the question")


### Intent Router Response Model

class IntentRouterResponse(BaseModel):
    question_relevant: bool
    answer: str = Field(description="If the question is not relevant, a short, friendly reply to the customer. Otherwise empty.")


def restore_table_lines(answer: str) -> str:
    """Models sometimes return a Markdown table on one line, which can't be displayed as a table."""

    if "\n" in answer or "||" not in answer or "---" not in answer:
        return answer

    start, end = answer.index("|"), answer.rindex("|") + 1
    table = answer[start:end].replace("||", "|\n|")
    return "\n\n".join(part.strip() for part in (answer[:start], table, answer[end:]) if part.strip())


### QnA Agent Node

# After this many agent calls the model has to answer with what it has found.
MAX_AGENT_CALLS = 3


@traceable(name="agent_node")
def agent_node(state) -> dict:

    template = prompt_template_config("api/agents/prompts/qa_agent.yaml", "qa_agent")
    prompt = template.render()

    tools = [get_formatted_item_context, get_formatted_reviews_context, FinalResponse]
    messages = [
        SystemMessage(content=prompt),
        *state.messages
    ]

    # Forcing an answer matters: ending on an unanswered tool call leaves a
    # history that providers reject, which would break the rest of the thread.
    if state.iteration + 1 >= MAX_AGENT_CALLS:
        final = groq_with_fallback(
            config.AGENT_MODEL,
            lambda model: model.with_structured_output(FinalResponse, method="json_schema")
        ).invoke(messages)

        return {
            "messages": [AIMessage(content=final.answer)],
            "iteration": state.iteration + 1,
            "answer": restore_table_lines(final.answer),
            "final_answer": True,
            "references": [reference.model_dump() for reference in final.references]
        }

    # "required" rules out a plain text reply, which has no product references.
    response = groq_with_fallback(
        config.AGENT_MODEL,
        lambda model: model.bind_tools(tools, tool_choice="required")
    ).invoke(messages)

    final_answer = False
    answer = ""
    references = []

    def sanitise_response(response):

        for tool_call in response.tool_calls:
            if tool_call.get("name") == "FinalResponse":
                answer = tool_call.get("args").get("answer")

        return AIMessage(content=answer)

    if len(response.tool_calls) > 0:
        for tool_call in response.tool_calls:
            if tool_call.get("name") == "FinalResponse":
                final_answer = True
                answer = tool_call.get("args").get("answer")
                references.extend(tool_call.get("args").get("references") or [])

                response = sanitise_response(response)
    else:
        answer = response.content

    return {
        "messages": [response],
        "iteration": state.iteration + 1,
        "answer": restore_table_lines(answer or ""),
        "final_answer": final_answer,
        "references": references
    }


### Intent Router Node

@traceable(name="route_intent")
def intent_router_node(state) -> dict:

    template = prompt_template_config("api/agents/prompts/intent_router_agent.yaml", "intent_router_agent")
    prompt = template.render()

    llm = groq_with_fallback(
        config.ROUTER_MODEL,
        lambda model: model.with_structured_output(IntentRouterResponse, method="function_calling")
    )

    response = llm.invoke(
        [
            SystemMessage(content=prompt),
            *state.messages
        ]
    )

    current_run = get_current_run_tree()
    trace_id = str(getattr(current_run, "trace_id", current_run.id)) if current_run else ""

    return {
        "question_relevant": response.question_relevant,
        "answer": response.answer,
        "trace_id": trace_id,
        "references": []
    }
