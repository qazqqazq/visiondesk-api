from fastapi import APIRouter, HTTPException, status

from app.api.deps import Db, DeviceDep
from app.schemas.license import LicenseActivate, LicenseStatus
from app.services.license_service import LicenseError, LicenseService

router = APIRouter(prefix="/licenses", tags=["licenses"])


@router.post("/activate", response_model=LicenseStatus)
async def activate(data: LicenseActivate, device: DeviceDep, db: Db):
    try:
        return await LicenseService(db).activate(device, data)
    except LicenseError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/status", response_model=LicenseStatus)
async def status(device: DeviceDep, db: Db):
    return await LicenseService(db).status(device)
