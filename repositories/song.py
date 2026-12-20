from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from typing import Optional, List

from models.song import SongSong
from dto.song import Song


class SongRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_records_count(self) -> int:
        statement = (
            select(func.count())
            .select_from(SongSong)
        )
        result = await self._db.execute(statement)
        return result.scalar_one()

    async def create(self, data: Song) -> Optional[SongSong]: 
        kw = data.to_dict()
        instance = SongSong(**kw)
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def bulk_create(self, data_list: list[Song]) -> Optional[List[SongSong]]:
        kw_s = (data.to_dict() for data in data_list)
        instances = [SongSong(**kw) for kw in kw_s]
        self._db.add_all(instances)
        await self._db.commit()
        return instances    

    async def get_by_id(self, song_id: int) -> Optional[SongSong]:
        statement = (
            select(SongSong)
            .where(SongSong.id == song_id)
        )
        instance = await self._db.execute(statement)
        return instance.scalar_one_or_none()
