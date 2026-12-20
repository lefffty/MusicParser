from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker

from models.album import AlbumsAlbum


class AlbumFactory(SQLAlchemyModelFactory):
    class Meta:
        model = AlbumsAlbum

    name = Faker("name")
    cover = Faker("name")
    publication_date = Faker("date_object")
