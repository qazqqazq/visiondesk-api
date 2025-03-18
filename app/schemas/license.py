from datetime import datetime

from pydantic import BaseModel, Field


class LicenseActivate(BaseModel):
    license_key: str = Field(min_length=6, max_length=64)


class LicenseStatus(BaseModel):
    active: bool
    plan: str | None = None
    expires_at: datetime | None = None
    devices_used: int = 0
    max_devices: int = 0
