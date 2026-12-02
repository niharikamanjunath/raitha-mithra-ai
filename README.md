# Raitha Mithra AI — Mandi Price Assistant for Karnataka Farmers

> *ರೈತ ಮಿತ್ರ (Raitha Mithra)* = the farmer's friend

Raitha Mithra tells farmers **where to sell** and **which schemes they qualify for**, in Kannada, Hindi or English.

- **Price questions** → answered from a daily mandi price lakehouse (dbt + DuckDB) with 7-day forecasts.
- **Scheme questions** → answered by RAG over government documents, with citations to the source page.
- One **LangGraph agent** routes each question; users reach it through a **Telegram bot** and a **Streamlit dashboard**.

Built entirely on free and open-source tools (₹0/month).

> **Status:** Phase 0 — project setup. See the [roadmap](#roadmap).

---

## Architecture (target)

```
data.gov.in + Agmarknet ─► Price pipeline (GitHub Actions, dbt) ─► Gold tables (DuckDB) ─┐
Open-Meteo ──────────────► Forecasting (statsforecast, MLflow) ─────────────────────────┤
Scheme PDFs + advisories ► Document pipeline (hash, parse, BGE-M3) ─► Qdrant ───────────┤
                                                                                        ▼
                                          Agent (LangGraph + FastAPI, Gemini / Ollama, Langfuse)
                                                          │
                                         Telegram bot ◄───┴───► Streamlit dashboard
```

## Quick start (Phase 0)

**Prerequisites:** Python 3.11+, Docker Desktop, Git, a free [data.gov.in](https://data.gov.in) API key.

```bash
git clone https://github.com/<you>/raitha-mithra-ai.git
cd raitha-mithra-ai

python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# macOS / Linux:         source .venv/bin/activate

pip install -e ".[dev]"
pre-commit install

cp .env.example .env        # Windows: copy .env.example .env
# then put your DATAGOV_API_KEY in .env

docker compose up -d        # Qdrant :6333, MLflow :5000, Langfuse :3000, API :8000
pytest -q                   # unit tests
python -m ingestion.probe_api          # first look at the live API
python -m ingestion.probe_api --all    # all Karnataka records today + market list
```

Check the services:

| Service | URL |
| --- | --- |
| API health | http://localhost:8000/health |
| MLflow | http://localhost:5000 |
| Langfuse | http://localhost:3000 (create an account + project, copy keys into `.env`) |
| Qdrant dashboard | http://localhost:6333/dashboard |

## Repo layout

```
config/            scope.yaml (state, crops, markets), settings loader
ingestion/         data.gov.in client, probe, later: daily pull, backfill, weather, doc crawler
transformations/   dbt project (Phase 1)
quality/           data quality checks (Phase 1)
ml/                forecasting (Phase 2)
rag/               parse, chunk, embed, freshness (Phase 3)
agent/             LangGraph graph, tools, guardrails (Phase 4)
api/               FastAPI service
apps/              telegram_bot/, dashboard/ (Phase 4)
evals/             golden question set + runner (Phase 5)
tests/             unit tests and fixtures
docs/              decisions, phase checklists, diagrams
```

## Roadmap

| Phase | Weeks | Outcome |
| --- | --- | --- |
| 0 — Setup | 1 | Repo, local services, API understood, history downloaded |
| 1 — Price platform | 2–4 | Bronze → Silver → Gold in dbt, tests, daily GitHub Actions run |
| 2 — Forecasting | 5 | 7-day forecasts that beat a naive baseline, tracked in MLflow |
| 3 — Document RAG | 6–7 | Incremental PDF pipeline, Qdrant, superseded-document filter |
| 4 — Agent + apps | 8–9 | LangGraph agent, Telegram bot, Streamlit dashboard, Kannada/Hindi |
| 5 — Evals + polish | 10 | Golden-set evals, Langfuse traces, CI, demo video |

## Production mapping

| This project (free) | Enterprise equivalent |
| --- | --- |
| DuckDB / Databricks Free Edition | Azure Databricks + ADLS Gen2 + Unity Catalog |
| GitHub Actions cron | ADF / Databricks Workflows |
| Gemini free tier / Ollama | Azure OpenAI |
| Qdrant | Azure AI Search |
| Docker Compose | Terraform |

## Data and attribution

Price data: [data.gov.in](https://data.gov.in) / Agmarknet, Government Open Data License – India (GODL).
Forecasts are estimates, not guarantees.

## License

MIT
