from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import transactions, reconciliation, agent
from db.database import init_db

app = FastAPI(title="ReconcileAI - Intelligent Reconciliation Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await init_db()

app.include_router(transactions.router, prefix="/api/transactions", tags=["Transactions"])
app.include_router(reconciliation.router, prefix="/api/reconciliation", tags=["Reconciliation"])
app.include_router(agent.router, prefix="/api/agent", tags=["AI Agent"])

@app.get("/health")
async def health():
    return {"status": "ok", "service": "ReconcileAI"}
