"""Mock inference worker — имитация отдельного C++ / ONNX процесса."""

import asyncio
import json
import logging
import random
import time

import httpx
from PIL import Image
import io

from app.core.config import get_settings
from app.utils.redis_client import get_redis, close_redis

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("worker_mock")


def fake_inference(width: int, height: int) -> dict:
    # не настоящий YOLO — демо-боксы для портфолио
    return {
        "detections": [
            {
                "label": "object",
                "confidence": round(random.uniform(0.7, 0.99), 3),
                "bbox": [0.12, 0.22, 0.35, 0.48],
            }
        ],
        "frame_width": width,
        "frame_height": height,
    }


async def process_once(client: httpx.AsyncClient, settings) -> bool:
    redis = await get_redis()
    item = await redis.brpop(settings.inference_queue, timeout=5)
    if not item:
        return False

    _, payload = item
    data = json.loads(payload)
    job_id = data["job_id"]
    hex_frame = await redis.get(f"visiondesk:frame:{job_id}")
    width, height = 640, 480
    if hex_frame:
        try:
            img = Image.open(io.BytesIO(bytes.fromhex(hex_frame)))
            width, height = img.size
        except Exception:
            pass

    t0 = time.perf_counter()
    await asyncio.sleep(random.uniform(0.02, 0.08))
    latency = int((time.perf_counter() - t0) * 1000)
    result = fake_inference(width, height)

    await client.post(
        f"{settings.api_internal_url}/api/v1/internal/jobs/complete",
        json={"job_id": job_id, "latency_ms": latency, "result": result, "error": None},
        headers={"X-Worker-Key": settings.worker_secret},
        timeout=10.0,
    )
    log.info("job %s done in %sms", job_id, latency)
    return True


async def main() -> None:
    settings = get_settings()
    log.info("worker listening queue=%s", settings.inference_queue)
    async with httpx.AsyncClient() as client:
        while True:
            try:
                await process_once(client, settings)
            except Exception:
                log.exception("worker loop error")
                await asyncio.sleep(1)


async def _run() -> None:
    try:
        await main()
    finally:
        await close_redis()


if __name__ == "__main__":
    asyncio.run(_run())
