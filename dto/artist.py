from collections.abc import MutableMapping
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse
from uuid import uuid4

from core.settings import settings
from dto.base import ToDictMixin
from dto.image import ImageDTO


@dataclass(frozen=True, slots=True)
class ArtistDTO(ToDictMixin):
    """
    Класс сущности <<Исполнитель>>
    """
    avatar: str             = "/avatar.png"
    description: str        = "description_placeholder"
    username: str           = field(default_factory=lambda: uuid4().hex)
    image: ImageDTO | None  = field(default=None)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ArtistDTO":
        image_data = data.get("image")
        image = ImageDTO.from_dict(image_data) if isinstance(image_data, dict) else None
        return cls(
            username=data["username"],
            avatar=data.get("avatar"),
            description=data.get("description"),
            image=image,
        )

    @classmethod
    def from_api(cls, data: MutableMapping[str, str | int | None | dict[str, str]]):
        images: list[dict[str, str]] = data.get("images", [])
        username: str = data["name"]
        description: str = data["profile"].strip().replace("\n", "").replace("\r", "")
        image = None
        if images:
            extension = PurePosixPath(urlparse(images[0]["resource_url"]).path).suffix
            path = Path(settings.artist_avatars_folder) / f"{username}{extension}"
            image = ImageDTO(username, uri=images[0]["resource_url"])
        else:
            path = Path(settings.default_artist_avatar_path)
        artist = ArtistDTO(username=username, avatar=path.as_posix(), description=description, image=image)
        return artist

    def to_dict(self) -> MutableMapping[str, Any | MutableMapping[str, str] | None]:
        d = {
            "username": self.username,
            "avatar": self.avatar,
            "description": self.description,
        }
        image = self.image.to_dict() if self.image else None
        d.update({"image": image})
        return d
