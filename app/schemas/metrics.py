from pydantic import BaseModel


class MetricsSnapshot(BaseModel):
    jobs_total: int
    jobs_done: int
    jobs_failed: int
    avg_latency_ms: float | None
    queue_depth: int
