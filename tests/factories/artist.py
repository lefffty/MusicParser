from factory import Faker
from factory.alchemy import SQLAlchemyModelFactory

from models.artist import ArtistArtist


class ArtistFactory(SQLAlchemyModelFactory):
    class Meta:
        model = ArtistArtist

    username = Faker("name")
    avatar = Faker("file_name", category="image", extension="png")
    description = Faker("sentence")
