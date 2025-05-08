import os

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
os.environ.setdefault("LICENSE_KEYS", "DEMO-KEY-001")
os.environ.setdefault("WORKER_SECRET", "test-worker")

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.utils import redis_client


@pytest_asyncio.fixture
async def client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, expire_on_commit=False)
    store: dict[str, str] = {}

    class FakeRedis:
        async def incr(self, k):
            store[k] = str(int(store.get(k, "0")) + 1)
            return int(store[k])

        async def expire(self, k, s):
            pass

        async def lpush(self, k, v):
            if not isinstance(store.get(k), list):
                store[k] = []
            store[k].insert(0, v)

        async def llen(self, k):
            v = store.get(k, [])
            return len(v) if isinstance(v, list) else 0

        async def setex(self, k, t, v):
            store[k] = v

        async def get(self, k):
            return store.get(k)

        async def ltrim(self, k, a, b):
            pass

        async def ping(self):
            return True

        async def brpop(self, k, timeout=0):
            return None

        async def aclose(self):
            pass

    fake = FakeRedis()

    async def override_db():
        async with factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_db
    redis_client._pool = fake

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
    redis_client._pool = None
    await engine.dispose()
