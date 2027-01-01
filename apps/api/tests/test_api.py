from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from api.api.processors import submit_feedback as feedback
from api.app import app


# Not used as a context manager, so the startup code that needs Postgres doesn't run.
client = TestClient(app)


@pytest.fixture
def langsmith(monkeypatch):
    fake = MagicMock()
    fake.read_project.return_value = SimpleNamespace(id="project-id")
    monkeypatch.setattr(feedback, "client", fake)
    feedback.tracing_project_id.cache_clear()
    yield fake
    feedback.tracing_project_id.cache_clear()


def feedback_body(**changes):
    return {"trace_id": str(uuid4()), "feedback_score": 1, "feedback_text": "", "feedback_source_type": "api", **changes}


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


@pytest.mark.parametrize("body", [
    {"query": "", "thread_id": "t"},
    {"query": "a" * 2001, "thread_id": "t"},
    {"query": "hi", "thread_id": "t" * 65},
    {"query": "hi"}
])
def test_bad_questions_are_rejected(body):
    assert client.post("/agent/", json=body).status_code == 422


@pytest.mark.parametrize("changes", [
    {"trace_id": "../x"}, {"feedback_score": 5}, {"feedback_text": "a" * 2001}, {"feedback_source_type": "other"}
])
def test_bad_feedback_is_rejected(langsmith, changes):
    assert client.post("/submit_feedback/", json=feedback_body(**changes)).status_code == 422
    langsmith.create_feedback.assert_not_called()


def test_feedback_includes_the_project(langsmith):
    response = client.post("/submit_feedback/", json=feedback_body(feedback_score=0, feedback_text="too slow"))
    assert response.status_code == 200
    calls = [call.kwargs for call in langsmith.create_feedback.call_args_list]
    assert [call["key"] for call in calls] == ["thumbs", "comment"]
    assert all(call["session_id"] == "project-id" for call in calls)


def test_other_websites_cannot_call_the_api():
    response = client.options("/agent/", headers={"Origin": "https://example.com", "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in response.headers
