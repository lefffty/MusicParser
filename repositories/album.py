from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from dto.album import AlbumDTO
from models.album import AlbumsAlbum


class AlbumRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_records_count(self) -> int:
        statement = (
            select(func.count())
            .select_from(AlbumsAlbum)
        )
        result = await self._db.execute(statement)
        return result.scalar_one()

    async def create(self, data: AlbumDTO) -> Optional[AlbumsAlbum]: 
        kw = data.to_dict()
        instance = AlbumsAlbum(**kw)
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def bulk_create(self, data_list: list[AlbumDTO]) -> Optional[List[AlbumsAlbum]]:
        kw_s = (data.to_dict() for data in data_list)
        instances = [AlbumsAlbum(**kw) for kw in kw_s]
        self._db.add_all(instances)
        await self._db.commit()
        return instances    

    async def get_by_id(self, album_id: int) -> Optional[AlbumsAlbum]:
        statement = (
            select(AlbumsAlbum)
            .where(AlbumsAlbum.id == album_id)
        )
        instance = await self._db.execute(statement)
        return instance.scalar_one_or_none()
