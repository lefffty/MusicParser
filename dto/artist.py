from collections.abc import MutableMapping
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, List
from uuid import uuid4
from urllib.parse import urlparse

from core.settings import settings
from dto.base import ToDictMixin
from dto.image import ImageDTO

DEFAULT_DESCRIPTION = "Описания нет"
UNKNOWN_ARTIST = "Неизвестный исполнитель"


@dataclass(frozen=True, slots=True)
class ArtistDTO(ToDictMixin):
    id: int                 = field(default_factory=lambda: uuid4().int)
    avatar: str             = settings.default_artist_avatar_path
    description: str        = DEFAULT_DESCRIPTION
    username: str           = UNKNOWN_ARTIST
    image: ImageDTO | None  = None

    @classmethod
    def from_dict(cls, data: dict[str, Any], from_artist: bool = True) -> "ArtistDTO":
        username = data.get("username") or data.get("name")
        id = data["id"]
        if from_artist:
            image_data: dict[str, Any] = data.get("image", None)
            image = ImageDTO.from_dict(image_data) if image_data else None
            avatar = data.get("avatar", settings.default_artist_avatar_path)
        else:
            import logging
            import json
            logger = logging.getLogger(__name__)
            logger.info("data: %s", json.dumps(data), extra={"stage": "parsing"})
            extension = PurePosixPath(urlparse(data["thumbnail_url"]).path).suffix
            avatar = (Path(settings.artist_avatars_folder) / f"{username}{extension}").as_posix()
            image = ImageDTO.from_dict({"username": data["name"], "uri": data["thumbnail_url"]})
        return cls(
            id=id,
            username=username,
            avatar=avatar,
            description=data.get("description", DEFAULT_DESCRIPTION),
            image=image,
        )

    @classmethod
    def from_api(cls, data: MutableMapping[str, Any]):
        id = data["id"]
        images: List[dict[str, str]] = data.get("images", [])
        username: str = data["name"]
        description: str = data["profile"].strip().replace("\n", "").replace("\r", "")
        image = None
        if images:
            extension = PurePosixPath(urlparse(images[0]["resource_url"]).path).suffix
            path = Path(settings.artist_avatars_folder) / f"{username}{extension}"
            image = ImageDTO(username, uri=images[0]["resource_url"])
        else:
            path = Path(settings.default_artist_avatar_path)
        return cls(id=id, username=username, avatar=path.as_posix(), description=description, image=image)

    def to_dict(self) -> MutableMapping[str, Any | MutableMapping[str, str] | None]:
        return {
            "id": self.id,
            "username": self.username,
            "avatar": self.avatar,
            "description": self.description,
            "image": self.image.to_dict() if self.image else None
        }
