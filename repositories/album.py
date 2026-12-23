from typing import List, Optional
from pathlib import Path
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from dto.album import AlbumDTO
from models.album import AlbumsAlbum, AlbumsAlbumartist, AlbumsAlbumgenre, AlbumsAlbumsong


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

    async def create(self, data: AlbumDTO) -> AlbumsAlbum: 
        kw = data.to_dict()
        instance = AlbumsAlbum(
            name=kw["name"],
            publication_date=datetime.fromisoformat(kw["publication_date"]),
            cover=Path(*Path(kw["cover"]).parts[-2:]).as_posix()
        )
        self._db.add(instance)
        await self._db.commit()
        return instance

    async def bulk_create(self, data_list: list[AlbumDTO]) -> Optional[List[AlbumsAlbum]]:
        kw_s = (data.to_dict() for data in data_list)
        instances = [
            AlbumsAlbum(
                name=kw["name"],
                publication_date=datetime.fromisoformat(kw["publication_date"]),
                cover=Path(*Path(kw["cover"]).parts[-2:]).as_posix()
            ) 
            for kw in kw_s
        ]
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

    async def add_artists(self, album: AlbumsAlbum, artists: List[AlbumsAlbumartist]) -> None:
        await self._db.refresh(album, attribute_names=["albums_albumartist"])
        album.albums_albumartist.extend(artists)
        await self._db.commit()

    async def add_songs(self, album: AlbumsAlbum, songs: List[AlbumsAlbumsong]) -> None:
        await self._db.refresh(album, attribute_names=["albums_albumsong"])
        album.albums_albumsong.extend(songs)
        await self._db.commit()

    async def add_genres(self, album: AlbumsAlbum, genres: List[AlbumsAlbumgenre]) -> None:
        await self._db.refresh(album, attribute_names=["albums_albumgenre"])
        album.albums_albumgenre.extend(genres)
        await self._db.commit()
    