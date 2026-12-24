import logging
from collections.abc import MutableMapping
from dataclasses import dataclass, field
from urllib.parse import urlparse
from datetime import datetime
from uuid import uuid4
from pathlib import Path, PurePosixPath
from typing import Any, List

from dto.base import ToDictMixin
from dto.genre import GenreDTO
from dto.image import ImageDTO
from dto.song import SongDTO, DEFAULT_DURATION, DEFAULT_NAME
from dto.artist import ArtistDTO
from core.settings import settings
from utils.duration import parse_string_to_duration

DEFAULT_DATE = datetime(1970, 1, 1)
DEFAULT_TITLE = "Без названия"
UNKNOWN_ARTIST = "Неизвестный исполнитель"
UNKNOWN_ALBUM = "Неизвестный альбом"

logger = logging.getLogger(__name__)


def _parse_publication_date(data: dict[str, Any]) -> datetime:
    raw = data.get("publication_date")
    if raw:
        return raw if isinstance(raw, datetime) else datetime.fromisoformat(str(raw))
    try:
        return datetime(int(data.get("year") or 0), 1, 1)
    except (TypeError, ValueError):
        return DEFAULT_DATE


def _parse_song(data: MutableMapping[str, Any]) -> SongDTO:
    title = (data.get("title") or data.get("name") or "").strip() or DEFAULT_NAME
    duration = parse_string_to_duration(data.get("duration") or "") or DEFAULT_DURATION
    return SongDTO(
        name=title,
        duration=duration
    )


def _parse_artist(item: Any, from_file: bool = False) -> ArtistDTO | None:
    if isinstance(item, dict):
        if from_file:
            return ArtistDTO.from_dict(item)
        else:
            return ArtistDTO.from_dict(item, False)
    if isinstance(item, str) and item.strip():
        return ArtistDTO(username=item.strip())
    return None


def _parse_genre(item: Any) -> GenreDTO | None:
    if isinstance(item, dict):
        return GenreDTO.from_dict(item)
    if isinstance(item, str):
        return GenreDTO(name=item)
    return None


def _parse_songs(data: List[MutableMapping[str, Any]] | None) -> List[SongDTO]:
    return [_parse_song(item) for item in (data or [])]


@dataclass(frozen=True, slots=True)
class AlbumDTO(ToDictMixin):
    master_id: int                      = field(default_factory=lambda: uuid4().int)
    name: str                           = field(default=DEFAULT_TITLE)
    publication_date: datetime          = field(default=DEFAULT_DATE)
    cover: str                          = field(default=settings.default_album_cover_path)
    image: ImageDTO | None              = field(default=None)
    songs: List[SongDTO]                = field(default_factory=list[SongDTO])
    genres: List[GenreDTO]              = field(default_factory=list[GenreDTO])
    artists: List[ArtistDTO]            = field(default_factory=list[ArtistDTO])

    @classmethod
    def from_dict(cls: type[AlbumDTO], data: dict[str, Any]) -> "AlbumDTO":
        image_data: dict[str, Any] | None = data.get("image")
        image = ImageDTO.from_dict(image_data) if isinstance(image_data, dict) else None
        artists: List[ArtistDTO] = []

        for artist in (data.get("artists") or []):
            a = _parse_artist(artist, True)
            if a:
                artists.append(a)

        return cls(
            master_id=data["master_id"],
            name=data["name"],
            publication_date=_parse_publication_date(data),
            cover=data.get("cover") or settings.default_album_cover_path,
            image=image,
            songs=_parse_songs(data.get("songs", [])),
            genres=[g for g in map(_parse_genre, data.get("genres") or []) if g],
            artists=artists,
        )

    @classmethod
    def from_api(cls: type[AlbumDTO], data: MutableMapping[str, Any]):
        master_id: int = data["id"]

        raw_title = (data.get("title") or "").strip()
        name = (
            raw_title.split(" - ", 1)[1].strip()
            if " - " in raw_title
            else (raw_title or UNKNOWN_ALBUM)
        )

        images = data.get("images") or []
        if images:
            uri = images[0]["resource_url"]
            ext = PurePosixPath(urlparse(uri).path).suffix or ".jpg"
            cover_path = Path(settings.album_covers_folder) / f"{name}{ext}"
            image = ImageDTO(name, uri=uri)
        else:
            cover_path = Path(settings.default_album_cover_path)
            image = None

        artists: List[ArtistDTO] = []
        for artist in (data.get("artists") or []):
            a = _parse_artist(artist, False)
            if a:
                artists.append(a)

        return cls(
            master_id=master_id,
            name=name,
            publication_date=_parse_publication_date(data),
            cover=cover_path.as_posix(),
            image=image,
            songs=_parse_songs(data.get("tracklist")),
            genres=[g for g in map(_parse_genre, data.get("genres") or []) if g],
            artists=artists,
        )

    def to_dict(self) -> MutableMapping[str, Any]:
        d: MutableMapping[str, Any] = {
            'master_id': self.master_id,
            'name': self.name,
            'publication_date': self.publication_date.isoformat(),
            'cover': self.cover,
            'image': self.image.to_dict() if self.image else None,
            'artists': [artist.to_dict() for artist in (self.artists or [])],
            'genres': [genre.to_dict() for genre in (self.genres or [])],
            'songs': [song.to_dict() for song in (self.songs or [])]
        }
        return d
