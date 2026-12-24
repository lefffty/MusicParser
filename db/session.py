from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from .engine import AsyncSessionLocal


@asynccontextmanager
async def get_session(autoflush: bool = False) -> AsyncGenerator[AsyncSession, Any]:
    async with AsyncSessionLocal(autoflush=autoflush) as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
