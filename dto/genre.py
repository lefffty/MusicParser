from dataclasses import dataclass
from collections.abc import MutableMapping
from typing import Any

from .base import ToDictMixin

DEFAULT_DESCRIPTION = "Описания пока нет."
DEFAULT_TITLE       = "Неизвестный жанр"


@dataclass(frozen=True, slots=True)
class GenreDTO(ToDictMixin):
    """
    Класс сущности <<Жанр>>
    """
    name: str           = DEFAULT_TITLE
    description: str    = DEFAULT_DESCRIPTION

    @classmethod
    def from_dict(cls, data: MutableMapping[str, Any]) -> "GenreDTO":
        return GenreDTO(
            name=data.get("name") or DEFAULT_TITLE,
            description=data.get("description") or DEFAULT_DESCRIPTION
        )
