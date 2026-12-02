# Phase 0 — Setup checklist

**Goal:** a working local stack, a real understanding of the price API, and history on disk.
**Done when:** `docker compose up -d` starts every service and a real API response is saved as a fixture.

## 1. Repo
- [ ] Create the public GitHub repo `raitha-mithra-ai` and push this skeleton
- [ ] Add topics: `data-engineering`, `dbt`, `duckdb`, `rag`, `langgraph`, `agritech`, `india`
- [ ] `pip install -e ".[dev]"` and `pre-commit install`
- [ ] `pytest -q` passes locally and in GitHub Actions (CI workflow)

## 2. Secrets
- [ ] Register on data.gov.in and generate an API key
- [ ] Put it in `.env` (never committed) as `DATAGOV_API_KEY`
- [ ] Add it as a GitHub Actions secret named `DATAGOV_API_KEY` (Settings → Secrets and variables → Actions)
- [ ] Open the dataset page and confirm the resource id in `.env` matches its API tab

## 3. Local services
- [ ] `docker compose up -d`
- [ ] http://localhost:8000/health returns `{"status": "ok"}`
- [ ] MLflow UI opens on :5000
- [ ] Langfuse opens on :3000 — create a user + project, paste the public/secret keys into `.env`
- [ ] Qdrant dashboard opens on :6333/dashboard
- [ ] Pin each image to the exact version that worked (edit `docker-compose.yml`)

## 4. Understand the API
- [ ] `python -m ingestion.probe_api` — read the printed fields and sample record
- [ ] Confirm which state filter key worked (`state` or `state.keyword`)
- [ ] `python -m ingestion.probe_api --all` — check `data/probe/markets.csv` and `commodities.csv`
- [ ] Note what dates come back: only today, or several days? (decides how backfill works)
- [ ] Run the probe again on a second day and compare
- [ ] Write findings in `docs/decisions/0002-price-api-findings.md` (fields, paging, quirks)

## 5. Fix the scope
- [ ] Correct commodity spellings in `config/scope.yaml` to match `commodities.csv`
- [ ] Decide markets: keep all Karnataka markets, or a shortlist for the MVP

## 6. History for backfill and forecasting
- [ ] Download Agmarknet history for Karnataka + the 10 crops (Ashoka CEDA Agmarknet portal)
- [ ] Save under `data/raw/agmarknet/` (git-ignored) and note the download date and source in the decisions doc

## 7. Share progress
- [ ] Short LinkedIn post: the problem, the plan, the architecture picture
