from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from api.agents.agents import restore_table_lines
from api.agents.llm import tool_history_as_text
from api.agents.tools import process_context


def test_tool_calls_become_plain_text_for_the_backup_model():
    call = AIMessage("", tool_calls=[{"name": "search", "args": {"query": "usb hub"}, "id": "1"}])
    messages = tool_history_as_text([HumanMessage("hi"), call, ToolMessage("4-port hub", tool_call_id="1"), AIMessage("Here")])
    assert [type(message) for message in messages] == [HumanMessage, HumanMessage, HumanMessage, AIMessage]
    assert "usb hub" in messages[1].content
    assert "4-port hub" in messages[2].content


def test_the_model_is_told_the_price():
    text = process_context.__wrapped__({
        "retrieved_context_ids": ["B01"],
        "retrieved_context": ["Headphones"],
        "retrieved_context_ratings": [4.5],
        "retrieved_context_prices": [149.95]
    })
    assert "price: $149.95" in text


def test_a_table_on_one_line_is_repaired():
    fixed = restore_table_lines("Compared.|A|B||---|---||1|2|I'd pick B.")
    assert fixed == "Compared.\n\n|A|B|\n|---|---|\n|1|2|\n\nI'd pick B."
    for fine in ("Plain answer", "|A|\n|---|\n|1|", "a || b"):
        assert restore_table_lines(fine) == fine
