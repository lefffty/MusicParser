from datetime import datetime, time
from pathlib import Path

import pytest

from core.settings import settings
from dto.album import (
    DEFAULT_DATE,
    DEFAULT_TITLE,
    UNKNOWN_ALBUM,
    AlbumDTO,
)
from dto.artist import ArtistDTO
from dto.genre import GenreDTO
from dto.image import ImageDTO
from dto.song import SongDTO


@pytest.fixture
def api_paths(monkeypatch):
    covers_folder = Path("test_assets") / "album_covers"
    avatars_folder = Path("test_assets") / "artist_avatars"
    monkeypatch.setattr(settings, "album_covers_folder", str(covers_folder))
    monkeypatch.setattr(settings, "artist_avatars_folder", str(avatars_folder))
    monkeypatch.setattr(settings, "default_album_cover_path", "defaults/album.jpg")
    monkeypatch.setattr(settings, "default_artist_avatar_path", "defaults/artist.png")
    return {
        "covers_folder": covers_folder,
        "avatars_folder": avatars_folder,
    }


class TestAlbumDTO:
    def test_default_values(self):
        dto = AlbumDTO()

        assert dto.name == DEFAULT_TITLE == "Без названия"
        assert dto.publication_date == DEFAULT_DATE == datetime(1970, 1, 1)
        assert dto.cover == settings.default_album_cover_path
        assert dto.image is None
        assert dto.songs == []
        assert dto.genres == []
        assert dto.artists == []

    def test_default_list_fields_are_not_shared(self):
        first = AlbumDTO()
        second = AlbumDTO()

        first.songs.append(SongDTO())
        first.genres.append(GenreDTO())
        first.artists.append(ArtistDTO())

        assert second.songs == []
        assert second.genres == []
        assert second.artists == []

    def test_to_dict_with_defaults(self):
        result = AlbumDTO().to_dict()

        assert result == {
            "name": DEFAULT_TITLE,
            "publication_date": "1970-01-01T00:00:00",
            "cover": settings.default_album_cover_path,
            "image": None,
            "artists": [],
            "genres": [],
            "songs": [],
        }

    def test_to_dict_serializes_nested_dtos(self):
        artist_image = ImageDTO(username="Kendrick Lamar", uri="https://cdn/artist.png")
        album_image = ImageDTO(username="Kendrick Lamar", uri="https://cdn/album.png")
        dto = AlbumDTO(
            name="Album",
            publication_date=datetime(2004, 3, 5, 12, 30),
            cover="covers/album.png",
            image=album_image,
            songs=[SongDTO(name="Track", duration=time(hour=1, minute=2, second=3))],
            genres=[GenreDTO(name="Hip-Hop", description="Hip-hop music")],
            artists=[
                ArtistDTO(
                    username="Kendrick Lamar",
                    avatar="avatars/kendrick.png",
                    description="Rapper",
                    image=artist_image,
                )
            ],
        )

        assert dto.to_dict() == {
            "name": "Album",
            "publication_date": "2004-03-05T12:30:00",
            "cover": "covers/album.png",
            "image": {
                "username": "Kendrick Lamar",
                "uri": "https://cdn/album.png",
            },
            "artists": [
                {
                    "username": "Kendrick Lamar",
                    "avatar": "avatars/kendrick.png",
                    "description": "Rapper",
                    "image": {
                        "username": "Kendrick Lamar",
                        "uri": "https://cdn/artist.png",
                    },
                }
            ],
            "genres": [
                {
                    "name": "Hip-Hop",
                    "description": "Hip-hop music",
                }
            ],
            "songs": [
                {
                    "name": "Track",
                    "duration": "01:02:03",
                }
            ],
        }

    def test_from_dict_builds_all_fields(self):
        data = {
            "name": "A Night at the Opera",
            "publication_date": "1975-11-21T10:15:00",
            "cover": "covers/opera.png",
            "image": {
                "username": "Queen",
                "uri": "https://cdn/opera.png",
            },
            "artists": [
                {
                    "username": "Queen",
                    "avatar": "avatars/queen.png",
                    "description": "British rock band",
                    "image": {
                        "username": "Queen",
                        "uri": "https://cdn/queen.png",
                    },
                },
                "  Freddie Mercury  ",
                None,
                42,
            ],
            "songs": [
                {
                    "name": "  Death on Two Legs  ",
                    "duration": "03:43",
                },
                {
                    "name": "   ",
                    "duration": "invalid",
                },
            ],
            "genres": [
                {
                    "name": "Rock",
                    "description": "Rock music",
                },
                "Art Rock",
                {"name": ""},
                None,
            ],
        }

        result = AlbumDTO.from_dict(data)

        assert result == AlbumDTO(
            name="A Night at the Opera",
            publication_date=datetime(1975, 11, 21, 10, 15),
            cover="covers/opera.png",
            image=ImageDTO(username="Queen", uri="https://cdn/opera.png"),
            artists=[
                ArtistDTO(
                    username="Queen",
                    avatar="avatars/queen.png",
                    description="British rock band",
                    image=ImageDTO(username="Queen", uri="https://cdn/queen.png"),
                ),
                ArtistDTO(username="Freddie Mercury"),
            ],
            songs=[
                SongDTO(
                    name="Death on Two Legs",
                    duration=time(hour=0, minute=3, second=43),
                ),
                SongDTO(name=DEFAULT_TITLE),
            ],
            genres=[
                GenreDTO(name="Rock", description="Rock music"),
                GenreDTO(name="Art Rock"),
                GenreDTO(),
            ],
        )

    @pytest.mark.parametrize(
        "data",
        [
            {"name": "Album"},
            {"name": "Album", "artists": None},
            {"name": "Album", "artists": []},
            {"name": "Album", "artists": [None, "", "   ", 42]},
        ],
    )
    def test_from_dict_supports_missing_or_empty_artists(self, data):
        result = AlbumDTO.from_dict(data)

        assert result == AlbumDTO(name="Album")

    def test_from_dict_falls_back_to_defaults_for_empty_optional_fields(self):
        data = {
            "name": "Album",
            "cover": "",
            "image": "not-a-dict",
            "artists": [],
        }

        result = AlbumDTO.from_dict(data)

        assert result.cover == settings.default_album_cover_path
        assert result.image is None
        assert result.publication_date == DEFAULT_DATE
        assert result.songs == []
        assert result.genres == []

    def test_from_api_builds_all_fields(self, api_paths):
        cover_url = "https://cdn.example/album/full.jpg?size=large"
        thumbnail_url = "https://cdn.example/artist/queen.png"
        data = {
            "title": "Queen - A Night at the Opera",
            "publication_date": "1975-11-21",
            "images": [
                {"resource_url": cover_url},
                {"resource_url": "https://cdn.example/ignored.png"},
            ],
            "artists": [
                {"name": "Queen", "thumbnail_url": thumbnail_url},
                "  Freddie Mercury  ",
                None,
            ],
            "tracklist": [
                {"name": "  Death on Two Legs  ", "duration": "03:43"},
                {"name": "   ", "duration": "invalid"},
            ],
            "genres": [
                "Rock",
                {"name": "Art Rock", "description": "Art rock music"},
                None,
            ],
        }

        result = AlbumDTO.from_api(data)

        assert result == AlbumDTO(
            name="A Night at the Opera",
            publication_date=datetime(1975, 11, 21),
            cover=(
                api_paths["covers_folder"] / "A Night at the Opera.jpg"
            ).as_posix(),
            image=ImageDTO(username="A Night at the Opera", uri=cover_url),
            artists=[
                ArtistDTO(
                    username="Queen",
                    avatar=(api_paths["avatars_folder"] / "Queen.png").as_posix(),
                    image=ImageDTO(username="Queen", uri=thumbnail_url),
                ),
                ArtistDTO(username="Freddie Mercury"),
            ],
            songs=[
                SongDTO(
                    name="Death on Two Legs",
                    duration=time(hour=0, minute=3, second=43),
                ),
                SongDTO(name=DEFAULT_TITLE),
            ],
            genres=[
                GenreDTO(name="Rock"),
                GenreDTO(name="Art Rock", description="Art rock music"),
            ],
        )

    @pytest.mark.parametrize("images", [[], None])
    def test_from_api_without_images_uses_default_cover_and_no_image(
        self,
        api_paths,
        images,
    ):
        data = {
            "title": "Album",
            "images": images,
            "artists": ["Artist"],
        }

        result = AlbumDTO.from_api(data)

        assert result.cover == Path(settings.default_album_cover_path).as_posix()
        assert result.image is None
        assert result.artists == [ArtistDTO(username="Artist")]
        assert result.songs == []
        assert result.genres == []

    @pytest.mark.parametrize(
        ("title", "expected_name"),
        [
            ("  Queen - A Night at the Opera  ", "A Night at the Opera"),
            ("Some Album", "Some Album"),
            ("Artist - Album - Deluxe", "Album - Deluxe"),
            ("Artist -  Album", "Album"),
            ("", UNKNOWN_ALBUM),
            ("   ", UNKNOWN_ALBUM),
            (None, UNKNOWN_ALBUM),
        ],
    )
    def test_from_api_extracts_name_from_title(
        self,
        api_paths,
        title,
        expected_name,
    ):
        result = AlbumDTO.from_api({"title": title})

        assert result.name == expected_name

    @pytest.mark.parametrize(
        ("image_url", "expected_filename"),
        [
            ("https://cdn.example/images/cover.png?size=large", "Album.png"),
            ("https://cdn.example/images/cover?size=large", "Album.jpg"),
        ],
    )
    def test_from_api_builds_cover_path_from_image_extension(
        self,
        api_paths,
        image_url,
        expected_filename,
    ):
        data = {
            "title": "Album",
            "images": [{"resource_url": image_url}],
        }

        result = AlbumDTO.from_api(data)

        assert result.cover == (
            api_paths["covers_folder"] / expected_filename
        ).as_posix()
        assert result.image == ImageDTO(username="Album", uri=image_url)

    @pytest.mark.parametrize("artists", [None, []])
    def test_from_api_supports_missing_or_empty_artists(self, api_paths, artists):
        data = {"title": "Album", "artists": artists}

        result = AlbumDTO.from_api(data)

        assert result.artists == []
