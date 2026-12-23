from collections.abc import MutableMapping
from dataclasses import dataclass
from datetime import time

from .base import ToDictMixin

DEFAULT_NAME = "Неизвестная композиция"
DEFAULT_DURATION = time(hour=0, minute=1, second=0)


@dataclass(frozen=True, slots=True)
class SongDTO(ToDictMixin):
    """
    Класс сущности <<Песня>>
    """
    name: str       = DEFAULT_NAME
    duration: time  = DEFAULT_DURATION

    def to_dict(self) -> MutableMapping[str, str | time]:
        return {
            'name': self.name,
            'duration': self.duration.isoformat()
        }
