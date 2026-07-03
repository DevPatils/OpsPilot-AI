# OpsPilot AI

> **An Autonomous AI Business Operations Platform built with LangGraph**

---

# Vision

OpsPilot AI is a production-grade AI application that allows employees to interact with an entire business using natural language.

Instead of navigating multiple dashboards, employees can simply ask questions like:

* "Show me customers who haven't purchased in the last 6 months."
* "Generate a quarterly sales report."
* "Email premium customers about our new pricing."
* "What does our refund policy say?"
* "Schedule meetings with the top 10 customers next week."

The system reasons about the request, chooses the appropriate tools, retrieves data from databases and documents, executes workflows, and returns a final response.

The goal of this project is **not** to build another chatbot.

The goal is to build an **AI-powered Business Operating System** that demonstrates real-world AI engineering skills.

---

# Project Objectives

This project is designed to prepare for AI Engineer and AI Application Engineer roles.

The project should demonstrate competency in:

* Production backend development
* AI orchestration
* LangGraph
* Tool Calling
* Retrieval-Augmented Generation (RAG)
* LLM APIs
* FastAPI
* Docker
* PostgreSQL
* Vector Databases
* AI Agents
* Prompt Engineering
* Modern AI application architecture
* Production deployment

The final project should look like something a startup could realistically build.

---

# Business Domain

The application represents a fictional e-commerce SaaS company.

The AI has access to:

## Structured Business Data

* Customers
* Orders
* Products
* Employees
* Meetings
* Support Tickets
* Tasks
* Invoices

Stored inside PostgreSQL.

---

## Unstructured Business Data

Company documentation including:

* Employee Handbook
* Refund Policy
* HR Policies
* Shipping Policy
* Sales Playbook
* SOP Documents
* Product Documentation
* Internal Wiki

Indexed inside Qdrant.

---

# High-Level Architecture

```text
                         React Dashboard
                               │
                     REST API / Streaming
                               │
                           FastAPI
                               │
                        LangGraph Agent
                               │
          ┌──────────────┬───────────────┬───────────────┐
          │              │               │               │
      SQL Tool      RAG Tool      Email Tool     Calendar Tool
          │              │               │               │
          ▼              ▼               ▼               ▼
    PostgreSQL        Qdrant       Email Service     Calendar API

```

---

# Core Features

## 1. Business Analytics

Examples

* Show monthly revenue
* Compare Q1 vs Q2
* Top selling products
* Customer growth
* Revenue by city

---

## 2. Customer Operations

Examples

* Find inactive customers
* Show premium customers
* Draft personalized emails
* Customer summaries

---

## 3. Finance

Examples

* Show unpaid invoices
* Generate reminders
* Payment reports

---

## 4. HR

Examples

* Employee lookup
* Leave policy search
* HR document retrieval

---

## 5. Company Knowledge

RAG-powered search across:

* PDFs
* Policies
* Documentation

Example:

"What is our refund policy?"

---

## 6. Report Generation

Generate

* PDF Reports
* CSV Exports
* KPI Summaries

---

## 7. Email Automation

Examples

* Personalized campaigns
* Reminder emails
* Approval workflow before sending

---

## 8. Calendar Automation

Examples

* Schedule meetings
* Create reminders
* Assign follow-ups

---

# Technology Stack

## Frontend

* React
* TypeScript
* Vite
* Tailwind CSS
* shadcn/ui
* TanStack Query
* React Hook Form

---

## Backend

* Python
* FastAPI
* SQLAlchemy
* Alembic
* Pydantic

---

## Database

* PostgreSQL

---

## AI

* LangGraph
* LangChain (building blocks)
* OpenAI API / Gemini API
* Hugging Face
* Sentence Transformers

---

## Retrieval

* Qdrant
* Embeddings
* Chunking
* Hybrid Search

---

## Infrastructure

* Docker
* Docker Compose
* Redis
* GitHub Actions

---

## Optional Future Additions

* Celery / ARQ
* Ollama
* Kubernetes
* AWS

---

# AI Architecture

Initially the system will contain a single Business Operations Agent.

```
Business Agent

├── SQL Tool
├── RAG Tool
├── Email Tool
├── Calendar Tool
├── Report Tool
└── Analytics Tool
```

Later versions will evolve into a multi-agent system.

```
Supervisor Agent

├── Sales Agent
├── Finance Agent
├── HR Agent
└── Operations Agent
```

Each specialized agent shares the same tool layer.

---

# LangGraph Workflow

```
START

↓

Receive User Request

↓

Planner

↓

Understand Intent

↓

Select Required Tools

↓

Execute Tool

↓

Need Another Tool?

↓

Yes ─────────────┐
                 │
                 ▼
         Execute Next Tool

↓

Generate Response

↓

Human Approval (if required)

↓

END
```

---

# Tool Layer

Each tool performs exactly one responsibility.

## SQL Tool

Purpose:

Query structured business data.

---

## RAG Tool

Purpose:

Search company documents.

---

## Email Tool

Purpose:

Generate and send emails.

Initially mocked.

Later Gmail integration.

---

## Calendar Tool

Purpose:

Create meetings and reminders.

---

## Report Tool

Purpose:

Generate PDF reports.

---

## Analytics Tool

Purpose:

Business KPI calculations.

---

## Export Tool

Purpose:

CSV and Excel exports.

---

# Database Schema

Core tables:

Customers

* id
* name
* email
* phone
* tier
* city
* created_at

Orders

* id
* customer_id
* product_id
* amount
* order_date
* status

Products

* id
* name
* category
* price
* stock

Employees

* id
* name
* department
* role

Meetings

* id
* employee_id
* customer_id
* date

Support Tickets

* id
* customer_id
* priority
* status

Invoices

* id
* customer_id
* amount
* paid

Tasks

* id
* employee_id
* status
* deadline

---

# RAG Dataset

The vector database should index:

* Employee Handbook
* Refund Policy
* HR Policy
* Sales SOP
* Shipping Policy
* Product Manuals
* Internal Documentation
* FAQ

---

# Project Folder Structure

```
opspilot-ai/
│
├── apps/
│   ├── web/
│   │   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── package.json
│   │
│   ├── api/
│   │   ├── app/
│   │   │   ├── routes/
│   │   │   ├── middleware/
│   │   │   ├── dependencies/
│   │   │   └── main.py
│   │   ├── pyproject.toml
│   │   └── Dockerfile
│   │
│   └── worker/
│       ├── jobs/
│       ├── queues/
│       └── Dockerfile
│
├── packages/
│   │
│   ├── agents/
│   │   ├── supervisor/
│   │   ├── sales/
│   │   ├── finance/
│   │   ├── hr/
│   │   └── operations/
│   │
│   ├── graph/
│   │   ├── builder.py
│   │   ├── state.py
│   │   ├── router.py
│   │   ├── memory.py
│   │   ├── nodes/
│   │   └── edges/
│   │
│   ├── tools/
│   │   ├── sql/
│   │   ├── rag/
│   │   ├── email/
│   │   ├── calendar/
│   │   ├── report/
│   │   └── analytics/
│   │
│   ├── rag/
│   │   ├── ingest.py
│   │   ├── chunking.py
│   │   ├── embeddings.py
│   │   ├── retriever.py
│   │   └── search.py
│   │
│   ├── ai/
│   │   ├── providers.py
│   │   ├── models.py
│   │   ├── streaming.py
│   │   └── token_counter.py
│   │
│   ├── database/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── migrations/
│   │   ├── seed/
│   │   └── connection.py
│   │
│   ├── prompts/
│   │   ├── planner.md
│   │   ├── sales.md
│   │   ├── finance.md
│   │   ├── hr.md
│   │   └── email.md
│   │
│   ├── schemas/
│   │
│   ├── shared/
│   │
│   └── evaluation/
│
├── infrastructure/
│   ├── postgres/
│   ├── qdrant/
│   └── redis/
│
├── docker/
│
├── scripts/
│   ├── seed_database.py
│   ├── load_documents.py
│   ├── generate_embeddings.py
│   └── generate_fake_data.py
│
├── docs/
│   ├── architecture.md
│   ├── graph.md
│   ├── rag.md
│   ├── prompts.md
│   ├── deployment.md
│   └── api.md
│
├── docker-compose.yml
├── turbo.json
├── pnpm-workspace.yaml
├── package.json
└── README.md
```

---

# Development Milestones

## Milestone 1 — Backend Foundation

Goal

Build the core application without AI.

Deliverables

* FastAPI
* PostgreSQL
* SQLAlchemy
* Alembic
* Docker
* Authentication
* CRUD APIs
* Seeded business database

---

## Milestone 2 — Natural Language Business Queries

Goal

Connect the LLM to the SQL Tool.

Topics

* LLM APIs
* Prompt Engineering
* Function Calling
* Structured Outputs

Example

"Show premium customers."

---

## Milestone 3 — LangGraph Integration

Goal

Replace simple request-response flow with a stateful graph.

Topics

* State
* Nodes
* Edges
* Conditional Routing
* Tool Execution
* Thread IDs
* Memory

---

## Milestone 4 — RAG

Goal

Allow the AI to answer questions using company documents.

Topics

* Chunking
* Embeddings
* Qdrant
* Retrieval
* Source Citation

---

## Milestone 5 — Business Automation

Goal

Allow the AI to perform actions.

Features

* Email Tool
* Calendar Tool
* Report Tool
* Export Tool

---

## Milestone 6 — Persistent Memory

Goal

Allow long-running conversations.

Features

* Thread IDs
* Checkpointing
* Conversation Continuation

Example

User:

"Generate a report."

Later:

"Email it."

---

## Milestone 7 — Multi-Agent System

Goal

Introduce specialized business agents.

Features

* Supervisor Agent
* Sales Agent
* Finance Agent
* HR Agent

---

## Milestone 8 — Production Readiness

Features

* Role-based access control
* Human approval workflows
* Logging
* Monitoring
* AI evaluation
* Docker Compose
* CI/CD
* Deployment

---

# Learning Outcomes

By the end of this project, the developer should have practical experience with:

* Python
* SQL
* PostgreSQL
* FastAPI
* Docker
* AI Fundamentals
* LLM APIs
* Prompt Engineering
* Function Calling
* Tool Calling
* LangGraph
* LangChain
* State Management
* Thread IDs
* AI Agents
* Retrieval-Augmented Generation
* Embeddings
* Vector Databases
* Production AI Architecture
* Modern Backend Development

---

# Long-Term Vision

The end goal is to build a production-quality AI platform that demonstrates how modern AI systems are engineered.

The focus is on creating a maintainable, modular, scalable application that mirrors real-world AI products rather than tutorial-style demos. Every architectural decision should prioritize clean separation of concerns, reusable components, testability, observability, and extensibility.

The finished project should be something that can confidently be showcased in a portfolio, discussed during senior AI engineering interviews, and extended into a real SaaS product.
