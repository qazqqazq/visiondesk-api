from fastapi import APIRouter

from app.api.deps import Db, RedisDep
from app.repositories.job_repo import JobRepo
from app.schemas.metrics import MetricsSnapshot
from app.core.config import get_settings

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("", response_model=MetricsSnapshot)
async def metrics(db: Db, redis: RedisDep):
    total, done, failed, avg = await JobRepo(db).metrics()
    depth = await redis.llen(get_settings().inference_queue)
    return MetricsSnapshot(
        jobs_total=total,
        jobs_done=done,
        jobs_failed=failed,
        avg_latency_ms=avg,
        queue_depth=depth,
    )
