from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from api.core.config import config


def tool_history_as_text(messages):
    """Rewrite past tool calls and their results as plain text.

    Gemini rejects tool calls it didn't make itself, because they lack its
    signature, so it couldn't otherwise continue a conversation Groq started.
    """

    result = []
    for message in messages:
        if isinstance(message, ToolMessage):
            result.append(HumanMessage(content=f"[Search results]\n{message.content}"))
        elif isinstance(message, AIMessage) and message.tool_calls:
            calls = "\n".join(f"{call['name']}: {call['args']}" for call in message.tool_calls)
            result.append(HumanMessage(content=f"[Searches already made]\n{calls}"))
        else:
            result.append(message)
    return result


def groq_with_fallback(model, prepare):
    """Use a Groq model, switching to Gemini if Groq fails or is rate limited.

    `prepare` adds tools or structured output. It runs on each model separately
    because that has to happen before the fallback is attached.
    """

    # Both providers offer OpenAI-compatible endpoints. No OpenAI account is used.
    groq = ChatOpenAI(
        model=model,
        api_key=config.GROQ_API_KEY,
        base_url="https://api.groq.com/openai/v1",
        max_retries=0,
        timeout=30
    )
    gemini = ChatOpenAI(
        model=config.FALLBACK_MODEL,
        api_key=config.GOOGLE_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        max_retries=2,
        timeout=60
    )

    return prepare(groq).with_fallbacks([RunnableLambda(tool_history_as_text) | prepare(gemini)])
