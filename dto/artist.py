from dataclasses import dataclass, field
from uuid import uuid4

from .base import ToDictMixin


@dataclass(frozen=True, slots=True)
class Artist(ToDictMixin):
    """
    Класс сущности <<Исполнитель>>
    """
    username: str       = field(default_factory=lambda: uuid4().hex)
    avatar: str         = "/avatar.png"
    description: str    = "description_placeholder"


@dataclass(frozen=True, slots=True)
class ArtistURL(ToDictMixin):
    username: str
    url: str
