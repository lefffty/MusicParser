from collections.abc import MutableMapping
from dataclasses import dataclass
from datetime import date

from .base import ToDictMixin


@dataclass(frozen=True, slots=True)
class AlbumURL(ToDictMixin):
    title: str
    url: str


@dataclass(frozen=True, slots=True)
class AlbumDTO(ToDictMixin):
    """
    Класс сущности <<Альбом>>
    """
    name: str = "album"
    publication_date: date = date(1970, 1, 1)
    cover_path: str = "/cover.jpg"

    @classmethod
    def from_api(cls, data: MutableMapping[str, str | int]):
        return AlbumDTO(name=data[""])

    def to_dict(self) -> dict[str, str | date]:
        return {
            'name': self.name,
            'publication_date': self.publication_date,
            'cover': self.cover_path,
        }
