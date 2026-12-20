from factory.alchemy import SQLAlchemyModelFactory
from factory import Faker

from models.song import SongSong


class SongFactory(SQLAlchemyModelFactory):
    class Meta:
        model = SongSong

    name = Faker("name")
    duration = Faker("time_object")
