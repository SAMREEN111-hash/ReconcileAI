from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from db.database import get_db, Transaction
from services.seed_service import generate_transaction_pairs
import uuid
from datetime import datetime

router = APIRouter()


@router.get("/")
async def get_transactions(
    source: str = Query(None),
    status: str = Query(None),
    limit: int = Query(50),
    db: AsyncSession = Depends(get_db)
):
    query = select(Transaction)
    if source:
        query = query.where(Transaction.source == source)
    if status:
        query = query.where(Transaction.status == status)
    query = query.limit(limit)
    result = await db.execute(query)
    txns = result.scalars().all()
    return {"transactions": [t.__dict__ for t in txns], "count": len(txns)}


@router.post("/seed")
async def seed_transactions(count: int = 20, db: AsyncSession = Depends(get_db)):
    """Generate realistic demo transactions."""
    # Clear existing
    from sqlalchemy import delete
    await db.execute(delete(Transaction))
    await db.commit()

    bank_txns, erp_txns = generate_transaction_pairs(count)

    for t in bank_txns + erp_txns:
        txn = Transaction(
            ref_id=t["ref_id"],
            source=t["source"],
            amount=t["amount"],
            currency=t["currency"],
            description=t["description"],
            txn_date=datetime.fromisoformat(t["txn_date"]),
            counterparty=t["counterparty"],
            status="UNMATCHED"
        )
        db.add(txn)

    await db.commit()
    return {"message": f"Seeded {len(bank_txns)} BANK + {len(erp_txns)} ERP transactions", "total": len(bank_txns) + len(erp_txns)}


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    total = await db.execute(select(func.count(Transaction.id)))
    matched = await db.execute(select(func.count(Transaction.id)).where(Transaction.status == "MATCHED"))
    unmatched = await db.execute(select(func.count(Transaction.id)).where(Transaction.status == "UNMATCHED"))
    partial = await db.execute(select(func.count(Transaction.id)).where(Transaction.status == "PARTIAL"))
    exceptions = await db.execute(select(func.count(Transaction.id)).where(Transaction.status == "EXCEPTION"))
    total_amount = await db.execute(select(func.sum(Transaction.amount)).where(Transaction.source == "BANK"))

    return {
        "total": total.scalar() or 0,
        "matched": matched.scalar() or 0,
        "unmatched": unmatched.scalar() or 0,
        "partial": partial.scalar() or 0,
        "exceptions": exceptions.scalar() or 0,
        "total_amount_inr": total_amount.scalar() or 0
    }
