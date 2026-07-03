# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Current State

Milestone 1 (backend foundation) is complete: `apps/web` (React/Vite frontend) and `apps/api` + `packages/database` (FastAPI + async SQLAlchemy + Alembic, Postgres via Docker) are scaffolded and working end-to-end for all 8 entities from the DB schema in `Projectcontext.md` — Customers, Products, Employees, Orders, Meetings, Support Tickets, Invoices, Tasks — each with full CRUD (model, Pydantic schema, repository, route), migrated into Postgres, plus a `/health` check. JWT authentication protects every business route, and the database is seeded with realistic fake data. No LangGraph, RAG, or AI wiring exists yet — don't build later-milestone features ahead of this; Milestone 2 (LLM → SQL tool) is next.

**Do not invent commands beyond what's below.** Only `apps/web` and `apps/api`/`packages/database` have real tooling right now; `apps/worker` and the `packages/agents|graph|tools|rag|ai|prompts` directories are still empty placeholders from the planned layout.

### Commands

Frontend (`apps/web`, from repo root):
- `pnpm --filter @opspilot/web dev` — Vite dev server
- `pnpm --filter @opspilot/web build` — production build (`tsc -b && vite build`)
- `pnpm --filter @opspilot/web lint` — oxlint

Backend (`apps/api` + `packages/database`) — single shared venv at repo-root `.venv`, all commands below run **from the repo root** (not from `apps/api`) so `packages.*` imports resolve:
- `docker compose --env-file .env up -d postgres` — start local Postgres (mapped to host port 5433, since 5432 is already taken by an unrelated container on this machine — see `.env`)
- `./.venv/Scripts/python.exe -m alembic revision --autogenerate -m "message"` — generate a migration after changing models in `packages/database/models/`
- `./.venv/Scripts/python.exe -m alembic upgrade head` — apply migrations
- `cd apps/api && PYTHONPATH=../.. ../../.venv/Scripts/python.exe -m uvicorn app.main:app --reload` — run the API (http://127.0.0.1:8000, docs at `/docs`)
- `./.venv/Scripts/python.exe -m pip install -e "./apps/api[dev]"` — (re)install after editing `apps/api/pyproject.toml`
- `./.venv/Scripts/python.exe -m scripts.seed_database` — **wipes** (`TRUNCATE ... RESTART IDENTITY CASCADE`) and reseeds all 8 tables with fake data via `Faker` (`scripts/generate_fake_data.py` has the per-entity generators). Always creates a known login: `admin@opspilot.ai` / `admin123`. Re-runnable any time you want a fresh dataset — it's meant to be destructive on every run, not incremental.

Env vars live in root `.env` (gitignored; copy from `.env.example`). `packages/database/config.py` loads it directly regardless of cwd.

### Authentication

Every business route (`/customers`, `/orders`, etc.) requires a Bearer JWT — only `/health` and `/auth/login` are open. Employees are the app's users (there's no separate "User" table); `Employee` has `email` + `hashed_password` (bcrypt, via `packages/shared/security.py`) alongside its business fields.

- `POST /auth/login` — OAuth2 password flow (form-encoded `username`/`password`, not JSON — this is what makes Swagger's "Authorize" button at `/docs` work out of the box). Returns `{"access_token", "token_type"}`.
- `GET /auth/me` — returns the current employee for a valid token; useful smoke test for the whole auth chain.
- `apps/api/app/dependencies/auth.py`'s `get_current_employee` decodes the JWT and loads the `Employee`; every other router passes `dependencies=[Depends(get_current_employee)]` at the `APIRouter(...)` level (not per-endpoint) to protect all its routes at once.
- JWT settings (`JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`) live in `.env`, loaded via `packages/shared/config.py` — same `env_file=REPO_ROOT/.env` pattern as `packages/database/config.py`.
- There's no public registration endpoint by design (internal-tool posture, not a SaaS signup flow) — new employees are created either by an already-authenticated `POST /employees` call or by the seed script writing directly to the DB.
- For Thunder Client/curl testing: login first to get a token, then add `Authorization: Bearer <token>` to every subsequent request manually — Thunder Client doesn't share Swagger's built-in "Authorize once, apply everywhere" convenience.

**Running the API in Docker instead of the venv** (`apps/api/Dockerfile`, image built with build context = repo root so it can `COPY packages/`):
- `docker compose --env-file .env up -d --build api` — build (if changed) and run the API container on `localhost:8000`, alongside `postgres`
- The `api` service talks to Postgres over the internal Docker network as `postgres:5432` (the service name, not `localhost:5433` — that host-mapped port is only reachable from outside the compose network). This is set via the `DATABASE_URL` env var in `docker-compose.yml`, which overrides the `.env`-file value that `packages/database/config.py` would otherwise load (the `.env` file itself isn't copied into the image — `.dockerignore` excludes it).
- Prefer running the API from the venv (`--reload`) during active development — it restarts instantly on save. Use the Docker container to check it actually works containerized, or as a step toward eventually running the whole stack (`api` + `worker` + `postgres` + `qdrant` + `redis`) via one `docker compose up`.

### Backend architecture notes

- `packages/database` is a shared package imported as `packages.database.*` — not pip-installed separately, just resolved via the repo root being on `sys.path` (hence running commands from repo root / setting `PYTHONPATH=../..`).
- Layering: `apps/api/app/routes/*.py` → `packages/database/repositories/*.py` (session-scoped data access) → `packages/database/models/*.py` (SQLAlchemy). Pydantic request/response schemas live in `packages/schemas/*.py`, not inline in routes.
- Routes commit (`await db.commit()`) themselves after repository calls; repositories only `flush()`/`refresh()`, they don't commit — keeps transaction boundaries at the request-handling layer.
- `Customer` (`packages/database/models/customer.py`, `packages/schemas/customer.py`, `packages/database/repositories/customer_repository.py`, `apps/api/app/routes/customers.py`) was the original reference implementation; the other 7 entities (Products, Employees, Orders, Meetings, Support Tickets, Invoices, Tasks) follow the identical 4-file pattern and are all registered in `apps/api/app/main.py`. Foreign keys: `Order.customer_id/product_id`, `Meeting.employee_id/customer_id`, `SupportTicket.customer_id`, `Invoice.customer_id`, `Task.employee_id` — no ORM `relationship()`s defined, routes work with plain FK integer columns.
- `packages/shared` holds cross-cutting utilities used by both `apps/api` and standalone scripts (not database- or API-specific) — currently just `security.py` (password hashing, JWT) + `config.py`.

**Known environment quirk on this machine**: Docker Desktop's Postgres container has spontaneously exited mid-session multiple times (unrelated to anything in this repo — no crash logs, no OOM). If a command suddenly fails with `ConnectionRefusedError`/`asyncpg` errors after previously working, check `docker compose ps` first — the container may have silently stopped. Data survives (`pgdata` volume persists), so `docker compose --env-file .env up -d postgres` recovers it.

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
