from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from typing import Optional, List

from models.artist import ArtistArtist
from dto.artist import Artist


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

    async def create(self, data: Artist) -> Optional[ArtistArtist]: 
        kw = data.to_dict()
        instance = ArtistArtist(**kw)
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def bulk_create(self, data_list: list[Artist]) -> Optional[List[ArtistArtist]]:
        kw_s = (data.to_dict() for data in data_list)
        instances = [ArtistArtist(**kw) for kw in kw_s]
        self._db.add_all(instances)
        await self._db.commit()
        return instances    

    async def get_by_id(self, artist_id: int) -> Optional[ArtistArtist]:
        statement = (
            select(ArtistArtist)
            .where(ArtistArtist.id == artist_id)
        )
        instance = await self._db.execute(statement)
        return instance.scalar_one_or_none()
