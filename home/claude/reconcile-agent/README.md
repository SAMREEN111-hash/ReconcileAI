# ReconcileAI — Intelligent Financial Reconciliation Agent

> An AI-powered autonomous agent that reconciles BANK vs ERP transactions using tool-calling, rule-based matching, and audit-ready reporting — built for enterprise fintech environments.

---

## What It Does

ReconcileAI is a full-stack AI agent application purpose-built for the **financial reconciliation** domain — the core problem that fintech platforms like RhythmFlows solve at scale.

The AI agent autonomously:
1. **Fetches** unmatched transactions from BANK and ERP sources
2. **Analyzes** each pair using financial matching rules (amount tolerance, date range, counterparty similarity)
3. **Matches** records with confidence scoring (MATCHED / PARTIAL)
4. **Flags exceptions** with severity ratings for human review
5. **Generates** a structured, audit-ready reconciliation report

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│              React Frontend (Vite)              │
│  Dashboard · AI Agent View · Transactions · Audit│
└──────────────────┬──────────────────────────────┘
                   │ REST API
┌──────────────────▼──────────────────────────────┐
│              FastAPI Backend (Python)            │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │         Reconciliation AI Agent          │  │
│  │                                          │  │
│  │  Tool 1: fetch_unmatched_transactions    │  │
│  │  Tool 2: attempt_match (w/ confidence)   │  │
│  │  Tool 3: flag_exception (w/ severity)    │  │
│  │  Tool 4: generate_reconciliation_report  │  │
│  │                                          │  │
│  │  Model: Claude claude-sonnet-4-20250514 (Anthropic) │  │
│  │  Pattern: Agentic tool-calling loop      │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  Routers: /api/transactions /api/agent          │
│           /api/reconciliation                   │
└──────────────────┬──────────────────────────────┘
                   │ SQLAlchemy Async ORM
┌──────────────────▼──────────────────────────────┐
│         PostgreSQL / SQLite Database             │
│  Tables: transactions · reconciliation_jobs      │
│          audit_logs                              │
└─────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Recharts |
| Backend | Python 3.11+, FastAPI, Uvicorn |
| AI Agent | Anthropic Claude claude-sonnet-4-20250514, Tool-calling (Agentic Loop) |
| ORM | SQLAlchemy (async) |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Migration | Alembic-ready schema |

---

## Domain Alignment: Financial Reconciliation

This project directly targets the reconciliation and payment systems domain:

| Business Problem | How ReconcileAI Solves It |
|-----------------|--------------------------|
| BANK vs ERP mismatches | AI agent cross-references both sources |
| Amount tolerance matching | Rule engine: ±0.01% exact, ±1% near match |
| Date drift detection | Configurable date tolerance window |
| Exception management | Severity-rated flagging with audit trail |
| Audit compliance | Immutable job logs + structured reports |
| Scale | Async FastAPI handles high-throughput ingestion |

---

## Running Locally

### Backend

```bash
cd backend
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY=your_key_here

uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

### Usage Flow

1. Open Dashboard → click **"Seed 20 Transactions"** (generates realistic BANK + ERP data)
2. Click **"Run AI Agent"** or go to AI Agent page
3. Watch the agent's tool-calling trace in real time
4. See matched/partial/exception breakdown + audit report
5. Explore Transactions and Audit Log pages

---

## API Endpoints

```
POST /api/transactions/seed        — Seed demo transaction data
GET  /api/transactions/            — List transactions (filter by source/status)
GET  /api/transactions/stats       — Aggregated statistics

POST /api/agent/run                — Trigger the AI reconciliation agent
GET  /api/agent/steps/{job_id}     — Get job details

GET  /api/reconciliation/jobs      — All reconciliation job history
GET  /api/reconciliation/audit     — Audit log
```

---

## AI Agent Design

The agent uses a **multi-turn agentic loop** — it decides which tools to call and in what order:

```python
# Simplified agent loop
while not done:
    response = claude.messages.create(
        model="claude-sonnet-4-20250514",
        tools=RECONCILIATION_TOOLS,
        messages=conversation_history
    )
    
    if response.stop_reason == "tool_use":
        results = execute_tools(response.tool_calls)
        conversation_history.append(results)
    else:
        break  # Agent finished
```

This is the same pattern used in production AI systems for autonomous task completion.

---

## Project Structure

```
reconcile-agent/
├── backend/
│   ├── main.py                    # FastAPI app entry
│   ├── agents/
│   │   └── reconcile_agent.py     # AI agent + tool definitions
│   ├── routers/
│   │   ├── transactions.py
│   │   ├── reconciliation.py
│   │   └── agent.py
│   ├── db/
│   │   └── database.py            # SQLAlchemy models
│   ├── services/
│   │   └── seed_service.py        # Demo data generator
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── pages/
    │   │   ├── Dashboard.jsx
    │   │   ├── AgentRun.jsx
    │   │   ├── Transactions.jsx
    │   │   └── AuditLog.jsx
    │   └── index.css
    └── vite.config.js
```

---

## Author

**Samreen Shaikh**  
GitHub: [SAMREEN111-hash](https://github.com/SAMREEN111-hash)  
Related: [AegisFlow AI](https://github.com/SAMREEN111-hash/AegisFlow-AI) — Enterprise Spring Boot reconciliation backend

---

*Built to demonstrate AI agent architecture applied to the financial reconciliation domain.*
