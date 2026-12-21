from collections.abc import MutableMapping
from dataclasses import dataclass
from datetime import time

from .base import ToDictMixin


@dataclass(frozen=True, slots=True)
class Song(ToDictMixin):
    """
    Класс сущности <<Песня>>
    """
    name: str       = "name_placeholder"
    duration: time  = time(hour=0, minute=1, second=0)

    def to_dict(self) -> MutableMapping[str, str | time]:
        return {
            'name': self.name,
            'duration': self.duration
        }
