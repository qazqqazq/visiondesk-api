from fastapi import APIRouter, Depends

from app.api.deps import Db, RedisDep, verify_worker
from app.schemas.job import WorkerComplete
from app.services.job_service import JobError, JobService

router = APIRouter(prefix="/internal", tags=["internal"], dependencies=[Depends(verify_worker)])


@router.post("/jobs/complete")
async def job_complete(data: WorkerComplete, db: Db, redis: RedisDep):
    try:
        await JobService(db, redis).complete(data)
    except JobError:
        pass
    return {"ok": True}
