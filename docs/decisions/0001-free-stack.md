# 0001 — Build on a free, open-source stack

**Status:** Accepted · Phase 0

## Context
This is a portfolio project that must stay live for months without a cloud bill. Trial credits expire;
a project that disappears after 30 days is worthless as a showcase.

## Decision
- Storage and compute: Parquet + DuckDB locally; optional public copy on a free tier (MotherDuck or Databricks Free Edition).
- Transformations: dbt-core with dbt-duckdb.
- Scheduling and CI: GitHub Actions (free for public repos).
- LLM: Gemini API free tier, with Ollama as a local fallback.
- Vector store, experiment tracking, LLM tracing: Qdrant, MLflow, Langfuse — all self-hosted via Docker Compose.

## Consequences
- ₹0 running cost; anyone can run the project with `docker compose up`.
- Free tiers have limits (rate limits, compute quotas). Mitigations: caching, small MVP scope, local fallbacks.
- Databricks Free Edition restricts outbound internet, so ingestion runs in GitHub Actions, not inside Databricks.
- Each component maps one-to-one to an Azure service (see the README), so the design ports to production by config.
