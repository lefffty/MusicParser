from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from dto.genre import GenreDTO
from models.genre import GenreGenre


class GenreRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_records_count(self) -> int:
        statement = (
            select(func.count())
            .select_from(GenreGenre)
        )
        result = await self._db.execute(statement)
        return result.scalar_one()

    async def create(self, data: GenreDTO) -> GenreGenre: 
        kw = data.to_dict()
        instance = GenreGenre(**kw)
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def bulk_create(self, data_list: list[GenreDTO]) -> Optional[List[GenreGenre]]:
        kw_s = (data.to_dict() for data in data_list)
        instances = [GenreGenre(**kw) for kw in kw_s]
        self._db.add_all(instances)
        await self._db.commit()
        return instances    

    async def get_by_id(self, genre_id: int) -> Optional[GenreGenre]:
        statement = (
            select(GenreGenre)
            .where(GenreGenre.id == genre_id)
        )
        instance = await self._db.execute(statement)
        return instance.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[GenreGenre]:
        statement = (
            select(GenreGenre)
            .where(GenreGenre.name == name)
        )
        instance = await self._db.execute(statement)
        return instance.scalar_one_or_none()
