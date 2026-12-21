from typing import List, Optional
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from dto.artist import ArtistDTO
from models.artist import ArtistArtist


class ArtistRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_records_count(self) -> int:
        statement = (
            select(func.count())
            .select_from(ArtistArtist)
        )
        result = await self._db.execute(statement)
        return result.scalar_one()

    async def create(self, data: ArtistDTO) -> Optional[ArtistArtist]: 
        kw = data.to_dict()
        avatar_path = Path(kw["avatar"])
        instance = ArtistArtist(
            username=kw["username"],
            avatar=Path(*avatar_path.parts[-2:]).as_posix(),
            description=kw["description"],
        )
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def bulk_create(self, data_list: list[ArtistDTO]) -> None:
        kw_s = (data.to_dict() for data in data_list)
        instances = (
            ArtistArtist(
                username=kw["username"], 
                avatar=Path(*Path(kw["avatar"]).parts[-2:]).as_posix(), 
                description=kw["description"],
            )
            for kw in kw_s
        )
        self._db.add_all(instances)
        await self._db.commit()

    async def get_by_id(self, artist_id: int) -> Optional[ArtistArtist]:
        statement = (
            select(ArtistArtist)
            .where(ArtistArtist.id == artist_id)
        )
        instance = await self._db.execute(statement)
        return instance.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[ArtistArtist]:
        statement = (
            select(ArtistArtist)
            .where(ArtistArtist.username == username.strip())
        )
        instance = await self._db.execute(statement)
        return instance.scalar_one_or_none()
