from types import SimpleNamespace

from langchain_core.messages import AIMessage, HumanMessage

from api.agents import agents


def test_every_answer_comes_with_its_products(monkeypatch):
    seen = {}
    reply = AIMessage(content="", tool_calls=[{
        "name": "FinalResponse",
        "args": {"answer": "Pick this.", "references": [{"id": "B01", "description": "Earbuds"}]},
        "id": "1"
    }])

    class Model:
        def bind_tools(self, tools, tool_choice):
            seen["tool_choice"] = tool_choice
            return SimpleNamespace(invoke=lambda messages: reply)

    monkeypatch.setattr(agents, "groq_with_fallback", lambda name, prepare: prepare(Model()))
    monkeypatch.setattr(agents, "prompt_template_config", lambda *_: SimpleNamespace(render=lambda: "prompt"))

    state = SimpleNamespace(messages=[HumanMessage(content="earbuds")], iteration=0)
    result = agents.agent_node.__wrapped__(state)

    assert seen["tool_choice"] == "required"
    assert result["final_answer"] is True
    assert result["references"] == [{"id": "B01", "description": "Earbuds"}]
