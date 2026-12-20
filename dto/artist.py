from dataclasses import dataclass

from .base import ToDictMixin


@dataclass(frozen=True, slots=True)
class Artist(ToDictMixin):
    """
    Класс сущности <<Исполнитель>>
    """
    username: str
    avatar: str
    description: str


@dataclass(frozen=True, slots=True)
class ArtistURL(ToDictMixin):
    username: str
    url: str
