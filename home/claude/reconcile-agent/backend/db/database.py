from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, Text, Boolean
from datetime import datetime
import enum

DATABASE_URL = "sqlite+aiosqlite:///./reconcile.db"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class MatchStatus(str, enum.Enum):
    MATCHED = "MATCHED"
    UNMATCHED = "UNMATCHED"
    PARTIAL = "PARTIAL"
    EXCEPTION = "EXCEPTION"

class TransactionSource(str, enum.Enum):
    BANK = "BANK"
    ERP = "ERP"

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    ref_id = Column(String, unique=True, index=True)
    source = Column(String)  # BANK or ERP
    amount = Column(Float)
    currency = Column(String, default="INR")
    description = Column(String)
    txn_date = Column(DateTime)
    counterparty = Column(String)
    status = Column(String, default="UNMATCHED")
    matched_with = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ReconciliationJob(Base):
    __tablename__ = "reconciliation_jobs"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True)
    status = Column(String, default="PENDING")  # PENDING, RUNNING, DONE
    total_transactions = Column(Integer, default=0)
    matched = Column(Integer, default=0)
    unmatched = Column(Integer, default=0)
    partial = Column(Integer, default=0)
    exceptions = Column(Integer, default=0)
    agent_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String)
    action = Column(String)
    detail = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
