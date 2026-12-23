import inspect
from typing import Any, AsyncGenerator, Generator, List

import pytest_asyncio
from factory.alchemy import SQLAlchemyModelFactory
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.pool import NullPool

import tests.factories as factories_module
from core.settings import settings
from models.base import Base
from repositories.album import AlbumRepository
from repositories.artist import ArtistRepository
from repositories.genre import GenreRepository
from repositories.song import SongRepository


@pytest_asyncio.fixture(scope="session")
async def db_engine() -> AsyncGenerator[AsyncSession, Any, None]:
    engine = create_async_engine(settings.test_db_uri, echo=True, poolclass=NullPool)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        tables = ", ".join(
            table.name
            for table in reversed(Base.metadata.sorted_tables)
        )
        await conn.execute(text(f"TRUNCATE TABLE {tables} RESTART IDENTITY CASCADE"))

    await engine.dispose()



@pytest_asyncio.fixture
async def db_session(db_engine: AsyncSession) -> Generator[AsyncSession, Any, None]:
    connection = await db_engine.connect()
    transaction = await connection.begin()

    async_session_factory = async_sessionmaker(
        bind=connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )

    session = async_session_factory()
    try:
        yield session
    finally:
        await session.close()
        await transaction.rollback()
        await connection.close()


@pytest_asyncio.fixture
async def album_repo(db_session: AsyncSession):
    return AlbumRepository(db_session)


@pytest_asyncio.fixture
async def artist_repo(db_session: AsyncSession):
    return ArtistRepository(db_session)


@pytest_asyncio.fixture
async def genre_repo(db_session: AsyncSession):
    return GenreRepository(db_session)


@pytest_asyncio.fixture
async def song_repo(db_session: AsyncSession):
    return SongRepository(db_session)


def get_factories_list() -> list[SQLAlchemyModelFactory]:
    factories: List[SQLAlchemyModelFactory] = []

    for _, value in inspect.getmembers(factories_module):
        if (
            inspect.isclass(value)
            and issubclass(value, SQLAlchemyModelFactory)
            and value is not SQLAlchemyModelFactory
        ):
            factories.append(value)

    return factories


@pytest_asyncio.fixture(autouse=True)
async def set_session(db_session):
    factories = get_factories_list()
    for factory in factories:
        factory._meta.sqlalchemy_session = db_session


@pytest_asyncio.fixture
async def album(db_session: AsyncSession):
    instance = factories_module.AlbumFactory()
    db_session.add(instance)
    await db_session.commit()
    return instance


@pytest_asyncio.fixture
async def artist(db_session: AsyncSession):
    instance = factories_module.ArtistFactory(username="test_username")
    db_session.add(instance)
    await db_session.commit()
    return instance


@pytest_asyncio.fixture
async def genre(db_session: AsyncSession):
    instance = factories_module.GenreFactory()
    db_session.add(instance)
    await db_session.commit()
    return instance


@pytest_asyncio.fixture
async def song(db_session: AsyncSession):
    instance = factories_module.SongFactory()
    db_session.add(instance)
    await db_session.commit()
    return instance
