from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from core.settings import settings


engine = create_async_engine(settings.db_uri, echo=True)

AsyncSessionLocal = async_sessionmaker(bind=engine, autoflush=True, expire_on_commit=False)
