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
| `deploy` | The live Docker setup and deploy scripts |
| `infra` | Terraform code for AWS |
| `apps/api/evals` | Search quality test. It needs a paid OpenAI key and hasn't been moved to the free models yet |

## From push to live

```mermaid
flowchart LR
    P[Push or pull request] --> T["Test<br/>website, API, Terraform"]
    P --> S["Build and scan<br/>Docker images"]
    T --> L["Start the live setup<br/>and check it"]
    S --> L
    L -->|main only| E["Upload images<br/>to AWS"]
    E --> D["Start the new version<br/>on the server"]
    D -->|unhealthy| R[Go back to the last version]
```

- **GitHub Actions** ([pipeline.yml](.github/workflows/pipeline.yml)) runs every step. The images it deploys are the same ones it tested.
- **Terraform** ([infra](infra)) creates the AWS server, network, permissions, image storage and spending alert.
- **Deploys** ([deploy](deploy)) check that the new version is healthy, and go back to the last one if it isn't.

Setup steps are in [deploy/README.md](deploy/README.md).

## Security

**Live site**
- Only the web server (Caddy) can be reached from the internet, over HTTPS. The databases have no internet access at all.
- Each visitor can ask 10 questions a minute and 40 a day, with 300 a day for everyone together.
- GitHub signs in to AWS with short-lived tokens, only from the `main` branch. It can upload images and run one fixed deploy command.
- There is no SSH. API keys are stored encrypted in AWS and never in the repo.

**App**
- Containers built here run as non-root users without extra Linux privileges.
- Questions and feedback are checked for size and format.
- Answers can't load images from other sites, so a malicious review can't use one to leak a chat.

**Every push** is scanned for leaked secrets, unsafe settings, and known flaws in packages and images.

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
