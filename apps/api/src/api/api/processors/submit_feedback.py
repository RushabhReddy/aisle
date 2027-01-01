from functools import lru_cache
from uuid import UUID

from langsmith import Client
from langsmith.utils import get_tracer_project


client = Client()


# LangSmith requires the project that owns the trace. It's looked up on the first
# feedback, not at startup, because a new project only exists once it has a trace.
@lru_cache(maxsize=1)
def tracing_project_id():
    return client.read_project(project_name=get_tracer_project()).id


def submit_feedback(trace_id: UUID, feedback_score: int = None, feedback_text: str = "", feedback_source_type: str = "api"):

    if feedback_score is not None:
        client.create_feedback(
            run_id=trace_id,
            session_id=tracing_project_id(),
            key="thumbs",
            score=feedback_score,
            feedback_source_type=feedback_source_type
        )

    if len(feedback_text) > 0:
        client.create_feedback(
            run_id=trace_id,
            session_id=tracing_project_id(),
            key="comment",
            value=feedback_text,
            feedback_source_type=feedback_source_type
        )
