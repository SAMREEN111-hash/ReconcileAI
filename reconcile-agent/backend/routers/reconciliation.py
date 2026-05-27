from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db.database import get_db, ReconciliationJob, AuditLog

router = APIRouter()


@router.get("/jobs")
async def get_jobs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ReconciliationJob).order_by(ReconciliationJob.created_at.desc()))
    jobs = result.scalars().all()
    return {"jobs": [j.__dict__ for j in jobs]}


@router.get("/jobs/{job_id}")
async def get_job(job_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ReconciliationJob).where(ReconciliationJob.job_id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        return {"error": "Job not found"}
    return job.__dict__


@router.get("/audit")
async def get_audit_log(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(50))
    logs = result.scalars().all()
    return {"logs": [l.__dict__ for l in logs]}
