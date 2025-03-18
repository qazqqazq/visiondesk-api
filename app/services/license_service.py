from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import hash_license_key
from app.models.device import Device
from app.models.license import License
from app.repositories.device_repo import DeviceRepo
from app.repositories.license_repo import LicenseRepo
from app.schemas.license import LicenseActivate, LicenseStatus


class LicenseError(Exception):
    pass


class LicenseService:
    def __init__(self, session: AsyncSession):
        self.devices = DeviceRepo(session)
        self.licenses = LicenseRepo(session)

    async def activate(self, device: Device, data: LicenseActivate) -> LicenseStatus:
        key = data.license_key.strip().upper()
        if key not in get_settings().valid_license_keys:
            raise LicenseError("invalid license key")

        key_hash = hash_license_key(key)
        lic = await self.licenses.by_hash(key_hash)
        if not lic:
            lic = License(
                key_hash=key_hash,
                plan="demo",
                max_devices=2,
                expires_at=datetime.now(UTC) + timedelta(days=30),
            )
            lic = await self.licenses.save(lic)

        if lic.expires_at and lic.expires_at < datetime.now(UTC):
            raise LicenseError("license expired")

        used = await self.licenses.count_devices(lic.id)
        if device.license_id != lic.id and used >= lic.max_devices:
            raise LicenseError("device limit reached")

        device.license_id = lic.id
        await self.devices.save(device)
        return await self.status(device)

    async def status(self, device: Device) -> LicenseStatus:
        if not device.license_id or not device.license:
            return LicenseStatus(active=False)

        lic = device.license
        active = lic.expires_at is None or lic.expires_at > datetime.now(UTC)
        used = await self.licenses.count_devices(lic.id)
        return LicenseStatus(
            active=active,
            plan=lic.plan,
            expires_at=lic.expires_at,
            devices_used=used,
            max_devices=lic.max_devices,
        )
