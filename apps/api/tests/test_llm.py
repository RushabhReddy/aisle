from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from api.agents.llm import tool_history_as_text


def test_tool_calls_become_plain_text_for_the_backup_model():
    call = AIMessage("", tool_calls=[{"name": "search", "args": {"query": "usb hub"}, "id": "1"}])
    messages = tool_history_as_text([HumanMessage("hi"), call, ToolMessage("4-port hub", tool_call_id="1"), AIMessage("Here")])
    assert [type(message) for message in messages] == [HumanMessage, HumanMessage, HumanMessage, AIMessage]
    assert "usb hub" in messages[1].content
    assert "4-port hub" in messages[2].content
