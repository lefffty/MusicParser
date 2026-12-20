from dataclasses import dataclass
from datetime import date

from .base import ToDictMixin


@dataclass(frozen=True, slots=True)
class AlbumURL(ToDictMixin):
    title: str
    url: str


@dataclass(frozen=True, slots=True)
class Album(ToDictMixin):
    """
    Класс сущности <<Альбом>>
    """
    name: str = "album"
    publication_date: date = date(1970, 1, 1)
    cover_path: str = "/cover.jpg"

    def to_dict(self) -> dict[str, str | date]:
        return {
            'name': self.name,
            'publication_date': self.publication_date,
            'cover': self.cover_path,
        }
