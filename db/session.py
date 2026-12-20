from sqlalchemy.ext.asyncio import AsyncSession

from typing import AsyncGenerator, Any
from contextlib import asynccontextmanager

from .engine import AsyncSessionLocal


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, Any]:
    async with AsyncSessionLocal() as session:
        async with session.begin():
            yield session
