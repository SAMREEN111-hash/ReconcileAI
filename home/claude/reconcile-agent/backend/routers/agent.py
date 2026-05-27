from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from db.database import get_db, Transaction, ReconciliationJob, AuditLog
from agents.reconcile_agent import run_reconciliation_agent
from datetime import datetime
import uuid

router = APIRouter()


@router.post("/run")
async def run_agent(db: AsyncSession = Depends(get_db)):
    """Trigger the AI reconciliation agent."""
    
    # Fetch unmatched transactions
    bank_result = await db.execute(
        select(Transaction).where(Transaction.source == "BANK", Transaction.status == "UNMATCHED")
    )
    erp_result = await db.execute(
        select(Transaction).where(Transaction.source == "ERP", Transaction.status == "UNMATCHED")
    )
    
    bank_txns = bank_result.scalars().all()
    erp_txns = erp_result.scalars().all()

    if not bank_txns and not erp_txns:
        raise HTTPException(status_code=400, detail="No unmatched transactions. Please seed data first.")

    job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"

    # Create job record
    job = ReconciliationJob(
        job_id=job_id,
        status="RUNNING",
        total_transactions=len(bank_txns) + len(erp_txns)
    )
    db.add(job)
    await db.commit()

    # Prepare data for agent
    transactions_data = {
        "bank": [
            {
                "ref_id": t.ref_id, "amount": t.amount, "currency": t.currency,
                "description": t.description, "txn_date": t.txn_date.isoformat(),
                "counterparty": t.counterparty
            } for t in bank_txns
        ],
        "erp": [
            {
                "ref_id": t.ref_id, "amount": t.amount, "currency": t.currency,
                "description": t.description, "txn_date": t.txn_date.isoformat(),
                "counterparty": t.counterparty
            } for t in erp_txns
        ]
    }

    # Run the AI agent
    result = await run_reconciliation_agent(transactions_data, job_id)

    # Parse agent results and update transaction statuses
    matched = 0
    unmatched = 0
    partial = 0
    exceptions = 0

    for step in result["agent_steps"]:
        if step["type"] == "tool_call":
            if step["tool"] == "attempt_match":
                bank_ref = step["input"].get("bank_ref")
                erp_ref = step["input"].get("erp_ref")
                status = step["result"].get("status", "UNMATCHED")
                
                await db.execute(
                    update(Transaction)
                    .where(Transaction.ref_id == bank_ref)
                    .values(status=status, matched_with=erp_ref)
                )
                await db.execute(
                    update(Transaction)
                    .where(Transaction.ref_id == erp_ref)
                    .values(status=status, matched_with=bank_ref)
                )
                
                if status == "MATCHED":
                    matched += 2
                elif status == "PARTIAL":
                    partial += 2

            elif step["tool"] == "flag_exception":
                ref_id = step["input"].get("ref_id")
                await db.execute(
                    update(Transaction)
                    .where(Transaction.ref_id == ref_id)
                    .values(status="EXCEPTION")
                )
                exceptions += 1

    # Update job
    await db.execute(
        update(ReconciliationJob)
        .where(ReconciliationJob.job_id == job_id)
        .values(
            status="DONE",
            matched=matched,
            unmatched=unmatched,
            partial=partial,
            exceptions=exceptions,
            agent_summary=result["agent_summary"],
            completed_at=datetime.utcnow()
        )
    )

    # Audit log
    db.add(AuditLog(
        job_id=job_id,
        action="AGENT_RUN_COMPLETE",
        detail=f"Matched: {matched}, Partial: {partial}, Exceptions: {exceptions}"
    ))

    await db.commit()

    return {
        "job_id": job_id,
        "status": "DONE",
        "matched": matched,
        "partial": partial,
        "exceptions": exceptions,
        "agent_steps": result["agent_steps"],
        "final_report": result["final_report"],
        "agent_summary": result["agent_summary"]
    }


@router.get("/steps/{job_id}")
async def get_agent_steps(job_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ReconciliationJob).where(ReconciliationJob.job_id == job_id)
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job.__dict__
