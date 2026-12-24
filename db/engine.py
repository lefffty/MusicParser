from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from core.settings import settings

engine = create_async_engine(settings.db_uri, echo=True)

AsyncSessionLocal = async_sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
