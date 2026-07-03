# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Current State

This repository is **pre-implementation**. It currently contains only `Projectcontext.md`, the project's spec/vision document. There is no source code, no package manifests, no Docker setup, and no test suite yet.

**Do not invent build/lint/test commands.** Until the scaffolding described below actually exists, there are none to run. When you scaffold a piece of this project, add the real commands for it to this file at that time (e.g. `pnpm --filter web dev`, `pytest apps/api`, `alembic upgrade head`), rather than assuming the ones implied by the planned stack.

## What OpsPilot AI Is

An autonomous AI business-operations platform: employees interact with a fictional e-commerce SaaS company's data and workflows using natural language (e.g. "Show me customers who haven't purchased in 6 months," "Email premium customers about new pricing," "What does our refund policy say?"). The system reasons about the request, selects tools, retrieves data, executes workflows, and returns a response — a LangGraph-orchestrated agent backend, not a simple chatbot wrapper.

Full details (business domain, feature list, DB schema sketch, milestones) live in `Projectcontext.md` — read it before starting implementation work, since it is the source of truth for scope and intent.

## Planned Architecture

```
React Dashboard → REST API / Streaming → FastAPI → LangGraph Agent
                                                         │
                          ┌──────────────┬───────────────┬───────────────┐
                      SQL Tool      RAG Tool      Email Tool     Calendar Tool
                          │              │               │               │
                      PostgreSQL      Qdrant       Email Service     Calendar API
```

- **Structured data** (customers, orders, products, employees, meetings, support tickets, tasks, invoices) lives in PostgreSQL, accessed via a SQL tool.
- **Unstructured data** (employee handbook, refund/HR/shipping policies, sales playbook, SOPs, product docs) is chunked, embedded, and indexed in Qdrant, accessed via a RAG tool.
- The agent layer starts as a single **Business Operations Agent** with tools (SQL, RAG, Email, Calendar, Report, Analytics, Export), each with exactly one responsibility. It is planned to evolve into a **Supervisor Agent** delegating to specialized Sales / Finance / HR / Operations agents that share the same tool layer — design new tools/agents with that eventual split in mind rather than hard-coupling logic to a single monolithic agent.
- The LangGraph workflow: receive request → planner determines intent → select tool(s) → execute → loop if another tool is needed → generate response → optional human-approval gate (e.g. before sending email) → end. Human-in-the-loop approval is a first-class step for side-effecting actions (email, calendar), not an afterthought.
- Conversations are expected to be long-running and stateful via LangGraph thread IDs/checkpointing (e.g. "Generate a report" now, "Email it" later in the same thread) — state/memory design should account for this from the start, not just single-turn request/response.

## Planned Monorepo Layout

The spec defines a pnpm/turborepo-style monorepo:

- `apps/web` — React + TypeScript + Vite + Tailwind + shadcn/ui + TanStack Query frontend.
- `apps/api` — FastAPI backend (`app/routes`, `app/middleware`, `app/dependencies`, `app/main.py`).
- `apps/worker` — background job/queue processing.
- `packages/agents` — supervisor + domain agents (sales, finance, hr, operations).
- `packages/graph` — LangGraph wiring: `builder.py`, `state.py`, `router.py`, `memory.py`, plus `nodes/` and `edges/`.
- `packages/tools` — one subpackage per tool (`sql/`, `rag/`, `email/`, `calendar/`, `report/`, `analytics/`), each a single-responsibility tool implementation.
- `packages/rag` — ingestion pipeline: `ingest.py`, `chunking.py`, `embeddings.py`, `retriever.py`, `search.py`.
- `packages/ai` — LLM provider abstraction (`providers.py`, `models.py`, `streaming.py`, `token_counter.py`) — supports swapping between OpenAI/Gemini/HF backends.
- `packages/database` — SQLAlchemy `models/`, `repositories/`, Alembic `migrations/`, `seed/`, `connection.py`.
- `packages/prompts` — prompt templates as markdown, one per agent/role (`planner.md`, `sales.md`, `finance.md`, `hr.md`, `email.md`).
- `packages/schemas`, `packages/shared`, `packages/evaluation` — cross-cutting Pydantic schemas, shared utilities, and AI eval harness respectively.
- `infrastructure/` — Postgres/Qdrant/Redis config; `docker/` and root `docker-compose.yml` for local orchestration.
- `scripts/` — one-off data tooling: `seed_database.py`, `load_documents.py`, `generate_embeddings.py`, `generate_fake_data.py`.

Key structural intent to preserve when building this out: **tools are single-purpose and shared across agents**, **prompts are external files, not inline strings**, and **the graph package owns orchestration state separately from individual tool/agent logic** — keep these boundaries clean as code is added rather than collapsing them for convenience.

## Build Order

The spec lays out an intentional milestone sequence — backend CRUD foundation first (no AI), then wire a single LLM→SQL tool call, then introduce LangGraph for stateful multi-tool orchestration, then RAG, then side-effecting automation tools (email/calendar) behind human approval, then persistent multi-turn memory, then the multi-agent supervisor split, then production hardening (RBAC, logging, monitoring, CI/CD). When picking up work here, check `Projectcontext.md`'s milestone list to gauge what's expected to exist at the current stage, since building later-milestone features (e.g. multi-agent supervisor) before earlier ones (e.g. the basic tool layer) would be premature.
