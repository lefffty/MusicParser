from dataclasses import dataclass
from datetime import time
from collections.abc import MutableMapping

from .base import ToDictMixin


@dataclass(frozen=True, slots=True)
class Song(ToDictMixin):
    """
    Класс сущности <<Песня>>
    """
    name: str
    duration: time

    def to_dict(self) -> MutableMapping[str, str | time]:
        return {
            'name': self.name,
            'duration': self.duration
        }
