from factory import Faker, SubFactory
from factory.alchemy import SQLAlchemyModelFactory

from models.album import (
    AlbumsAlbum, 
    AlbumsAlbumartist, 
    AlbumsAlbumgenre, 
    AlbumsAlbumsong
)

from tests.factories.artist import ArtistFactory
from tests.factories.song import SongFactory
from tests.factories.genre import GenreFactory


class AlbumFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AlbumsAlbum

    name = Faker("name")
    cover = Faker("name")
    publication_date = Faker("date_object")


class AlbumsAlbumartistFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AlbumsAlbumartist

    album = SubFactory(AlbumFactory)
    artist = SubFactory(ArtistFactory)


class AlbumsAlbumgenreFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AlbumsAlbumgenre

    album = SubFactory(AlbumFactory)
    genre = SubFactory(GenreFactory)


class AlbumsAlbumsongFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AlbumsAlbumsong

    album = SubFactory(AlbumFactory)
    song = SubFactory(SongFactory)
