from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.device import Device
from app.models.license import License


class LicenseRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def by_hash(self, key_hash: str) -> License | None:
        return (await self.session.execute(select(License).where(License.key_hash == key_hash))).scalar_one_or_none()

    async def count_devices(self, license_id: int) -> int:
        q = select(func.count()).select_from(Device).where(Device.license_id == license_id)
        return (await self.session.execute(q)).scalar_one()

    async def save(self, lic: License) -> License:
        self.session.add(lic)
        await self.session.flush()
        return lic
