from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker

from models.genre import GenreGenre


class GenreFactory(SQLAlchemyModelFactory):
    class Meta:
        model = GenreGenre

    name = Faker("name")
    description = Faker("sentence")
