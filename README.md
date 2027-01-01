# Aisle

Aisle is an AI shopping assistant for electronics. Ask a question in plain English and it searches real Amazon products and customer reviews, then replies with recommendations, photos and prices.

It runs as six Docker containers started with one command, and uses free AI models with an automatic backup.

## How it works

```mermaid
flowchart TD
    B[Browser] --> W["web<br/>Next.js, port 3000"]
    W --> A["api<br/>FastAPI + LangGraph agent, port 8000"]
    A -->|writes answers| G["Groq<br/>(Gemini as backup)"]
    A -->|searches products and reviews| Q[(Qdrant)]
    A -->|remembers conversations| P[(PostgreSQL)]
    A -->|records steps and feedback| L[LangSmith]
    X[Other AI apps] --> I["items_mcp_server<br/>port 8002"]
    X --> R["reviews_mcp_server<br/>port 8001"]
    I --> Q
    R --> Q
```

1. A small model checks that the question is about shopping.
2. The agent searches products by meaning and by keyword, and looks up reviews when they help.
3. It writes the answer. If Groq fails or reaches its free limit, Gemini takes over.

The two MCP servers offer the same searches to outside AI tools. The chat doesn't use them.

## Run it

You need Docker and free API keys from [Groq](https://console.groq.com/keys), [Google AI Studio](https://aistudio.google.com/apikey) and [LangSmith](https://smith.langchain.com).

```bash
cp env.example .env        # then add your keys
make run-docker-compose
```

In a second terminal, load the sample data (500 products and up to 1,500 reviews):

```bash
docker compose run --rm api python -m api.ingest
```

Open http://localhost:3000. Stop everything with `docker compose down`.

## Project structure

| Folder | What it holds |
|---|---|
| `apps/web` | The website |
| `apps/api` | The API, the shopping agent and the data loader |
| `apps/items_mcp_server`, `apps/reviews_mcp_server` | Product and review search over MCP |
| `apps/api/evals` | Search quality test. It needs a paid OpenAI key and hasn't been moved to the free models yet |

## Security

- Ports are only open on your own computer, because the app has no login.
- The containers built here run as non-root users without extra Linux privileges.
- API keys stay in `.env`, which git ignores. Only the API container receives them.
- Questions and feedback are checked for size and format.
- Answers can't load images from other sites, so a malicious review can't use one to leak a chat.

Before putting it on the internet, add a login, rate limits, HTTPS and a private database password.

## Data

Products and reviews come from [Amazon Reviews 2023](https://amazon-reviews-2023.github.io/) by the McAuley Lab at UC San Diego. They were collected in 2023, so prices and ratings may be out of date.

```bibtex
@article{hou2024bridging,
  title={Bridging Language and Items for Retrieval and Recommendation},
  author={Hou, Yupeng and Li, Jiacheng and He, Zhankui and Yan, An and Chen, Xiusi and McAuley, Julian},
  journal={arXiv preprint arXiv:2403.03952},
  year={2024}
}
```

## License

Apache 2.0, see [LICENSE](LICENSE).
