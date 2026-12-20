from dataclasses import dataclass

from .base import ToDictMixin


@dataclass(frozen=True, slots=True)
class Genre(ToDictMixin):
    """
    Класс сущности <<Жанр>>
    """
    name: str           = "name_placeholder"
    description: str    = "description_placeholder"
