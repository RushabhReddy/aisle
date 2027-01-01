FROM python:3.12-slim-trixie AS build

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV UV_PYTHON_DOWNLOADS=never
ENV FASTEMBED_CACHE_PATH=/app/.fastembed

COPY pyproject.toml uv.lock ./
COPY apps/reviews_mcp_server ./apps/reviews_mcp_server

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --package reviews-mcp-server

# Include the embedding model so containers start without downloading it
RUN .venv/bin/python -c "from fastembed import TextEmbedding; TextEmbedding('BAAI/bge-small-en-v1.5')"


FROM python:3.12-slim-trixie

# Security fixes released since the base image was published
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

RUN useradd --system --create-home app

COPY --from=build --chown=app:app /app /app

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH=/app/apps/reviews_mcp_server/src
ENV PYTHONOPTIMIZE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV FASTEMBED_CACHE_PATH=/app/.fastembed

USER app

EXPOSE 8000

WORKDIR /app/apps/reviews_mcp_server/src

CMD ["python", "-m", "reviews_mcp_server.main"]
