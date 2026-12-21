from dataclasses import dataclass
from typing import Any

from dto.base import ToDictMixin


@dataclass(frozen=True, slots=True)
class ImageDTO(ToDictMixin):
    username: str
    uri: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ImageDTO":
        return cls(username=data["username"], uri=data["uri"])
    