from enum import Enum
from typing import TypeAlias, Literal


PER_PAGES = [
   2,
   5,
   25,
   50,
   100,
   250,
]


class Genres(str, Enum):
   BLUES = "Blues"
   BRASS_AND_MILITARY = "Brass & Military"
   CHILDREN_S = "Children's"
   CLASSICAL = "Classical"
   ELECTRONIC = "Electronic"
   FOLK_WORLD_AND_COUNTRY = "Folk, World, & Country"
   FUNK_SOUL = "Funk / Soul"
   HIP_HOP = "Hip Hop"
   JAZZ = "Jazz"
   LATIN = "Latin"
   NON_MUSIC = "Non-Music"
   POP = "Pop"
   REGGAE = "Reggae"
   ROCK = "Rock"
   STAGE_AND_SCREEN = "Stage & Screen"


Domain: TypeAlias = Literal["artists", "albums"]
DumpType: TypeAlias = Literal["list", "detail"]
