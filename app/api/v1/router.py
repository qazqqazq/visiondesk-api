from fastapi import APIRouter

from app.api.v1 import devices, frames, internal, licenses, metrics

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(devices.router)
api_router.include_router(licenses.router)
api_router.include_router(frames.router)
api_router.include_router(metrics.router)
api_router.include_router(internal.router)
