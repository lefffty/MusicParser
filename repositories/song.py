from typing import List, Optional
from datetime import time

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from dto.song import SongDTO
from models.song import SongSong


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

    async def create(self, data: SongDTO) -> SongSong: 
        kw = data.to_dict()
        kw.update({
            "duration": time.fromisoformat(kw["duration"]),
        })
        instance = SongSong(**kw)
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def bulk_create(self, data_list: list[SongDTO]) -> Optional[List[SongSong]]:
        if not data_list:
            return []
        instances: list[SongSong] = []
        for data in data_list:
            kw = data.to_dict()
            instances.append(
                SongSong(
                    name=kw["name"],
                    duration=time.fromisoformat(kw["duration"]),
                )
            )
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
