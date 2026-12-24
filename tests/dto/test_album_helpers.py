from datetime import datetime, time, timezone
from pathlib import Path

import pytest

from core.settings import settings
from dto.album import (
    DEFAULT_DATE,
    DEFAULT_DURATION,
    DEFAULT_NAME,          # ← подставьте реальное имя константы из dto/album.py
    _parse_artist,
    _parse_genre,
    _parse_publication_date,
    _parse_song,
    _parse_songs,
)
from dto.artist import DEFAULT_DESCRIPTION as DEFAULT_ARTIST_DESCRIPTION
from dto.artist import ArtistDTO
from dto.genre import GenreDTO
from dto.image import ImageDTO
from dto.song import SongDTO


class TestParsePublicationDate:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("2004-03-05", datetime(2004, 3, 5)),
            ("2004-03-05T12:30:45", datetime(2004, 3, 5, 12, 30, 45)),
            (
                "2004-03-05T12:30:45+00:00",
                datetime(2004, 3, 5, 12, 30, 45, tzinfo=timezone.utc),
            ),
        ],
    )
    def test_parses_iso_publication_date(self, raw, expected):
        assert _parse_publication_date({"publication_date": raw}) == expected

    def test_returns_datetime_instance_unchanged(self):
        value = datetime(2004, 3, 5, 12, 30, tzinfo=timezone.utc)

        result = _parse_publication_date({"publication_date": value})

        assert result is value

    def test_publication_date_takes_priority_over_year(self):
        data = {"publication_date": "2004-03-05", "year": 1999}

        result = _parse_publication_date(data)

        assert result == datetime(2004, 3, 5)

    @pytest.mark.parametrize("year", ["2004", 2004])
    def test_builds_first_january_from_year(self, year):
        result = _parse_publication_date({"year": year})

        assert result == datetime(2004, 1, 1)

    @pytest.mark.parametrize("raw", [None, ""])
    def test_uses_year_when_publication_date_is_empty(self, raw):
        data = {"publication_date": raw, "year": "2004"}

        result = _parse_publication_date(data)

        assert result == datetime(2004, 1, 1)

    @pytest.mark.parametrize("year", [None, "", "not-a-year", -1, 0])
    def test_falls_back_to_default_for_invalid_year(self, year):
        result = _parse_publication_date({"year": year})

        assert result == DEFAULT_DATE

    def test_falls_back_to_default_when_year_is_missing(self):
        assert _parse_publication_date({}) == DEFAULT_DATE


class TestParseSong:
    def test_builds_song_from_name_and_duration(self):
        data = {"name": "  Bohemian Rhapsody  ", "duration": "05:55"}

        result = _parse_song(data)

        assert result == SongDTO(
            name="Bohemian Rhapsody",
            duration=time(hour=0, minute=5, second=55),
        )

    def test_parses_duration_with_hours(self):
        result = _parse_song({"name": "Song", "duration": "01:02:03"})

        assert result.duration == time(hour=1, minute=2, second=3)

    def test_parses_duration_containing_only_seconds(self):
        result = _parse_song({"name": "Song", "duration": "45"})

        assert result.duration == time(second=45)

    @pytest.mark.parametrize(
        "data",
        [
            {},
            {"name": None, "duration": None},
            {"name": "", "duration": ""},
            {"name": "   ", "duration": "   "},
        ],
    )
    def test_uses_defaults_for_missing_or_blank_values(self, data):
        assert _parse_song(data) == SongDTO(
            name=DEFAULT_NAME,
            duration=DEFAULT_DURATION,
        )

    @pytest.mark.parametrize("duration", ["invalid", "99:00"])
    def test_uses_default_duration_when_duration_cannot_be_parsed(self, duration):
        result = _parse_song({"name": "Song", "duration": duration})

        assert result.duration == DEFAULT_DURATION

    def test_uses_default_title_for_blank_name(self):
        result = _parse_song({"name": "   ", "duration": "01:00"})

        assert result.name == DEFAULT_NAME
        assert result.duration == time(minute=1)


class TestParseArtist:
    def test_builds_artist_from_file_dict(self):
        image_data = {"username": "Queen", "uri": "https://cdn.example/queen.png"}
        data = {
            "id": 42,
            "username": "Queen",
            "avatar": "avatars/queen.png",
            "description": "British rock band",
            "image": image_data,
        }

        result = _parse_artist(data, from_file=True)

        assert result == ArtistDTO(
            id=42,
            username="Queen",
            avatar="avatars/queen.png",
            description="British rock band",
            image=ImageDTO.from_dict(image_data),
        )

    def test_builds_artist_from_api_dict_by_default(self, monkeypatch):
        avatars_folder = Path("test_assets") / "artist_avatars"
        monkeypatch.setattr(settings, "artist_avatars_folder", str(avatars_folder))
        thumbnail_url = "https://cdn.example/queen.webp?size=large"
        data = {"id": 42, "name": "Queen", "thumbnail_url": thumbnail_url}

        result = _parse_artist(data)

        assert result == ArtistDTO(
            id=42,
            username="Queen",
            avatar=(avatars_folder / "Queen.webp").as_posix(),
            description=DEFAULT_ARTIST_DESCRIPTION,
            image=ImageDTO(username="Queen", uri=thumbnail_url),
        )

    @pytest.mark.parametrize("item", ["Queen", "  Queen  "])
    def test_builds_artist_from_non_empty_string(self, item):
        result = _parse_artist(item)

        assert isinstance(result, ArtistDTO)
        assert result.username == "Queen"
        assert result.avatar == settings.default_artist_avatar_path
        assert result.image is None

    @pytest.mark.parametrize("item", [None, "", "   ", 42, ["Queen"]])
    def test_returns_none_for_unsupported_or_blank_item(self, item):
        assert _parse_artist(item) is None


class TestParseGenre:
    def test_builds_genre_from_dict(self):
        result = _parse_genre({"name": "Rock", "description": "Guitar music"})

        assert result == GenreDTO(name="Rock", description="Guitar music")

    def test_builds_genre_from_dict_with_defaults(self):
        assert _parse_genre({}) == GenreDTO()

    def test_builds_genre_from_string(self):
        result = _parse_genre("Rock")

        assert result == GenreDTO(name="Rock")

    @pytest.mark.parametrize("item", [None, 42, ["Rock"]])
    def test_returns_none_for_unsupported_item(self, item):
        assert _parse_genre(item) is None


class TestParseSongs:
    @pytest.mark.parametrize("data", [None, []])
    def test_returns_empty_list_for_no_songs(self, data):
        result = _parse_songs(data)

        assert result == []
        if data is not None:
            assert result is not data

    def test_builds_each_song(self):
        data = [
            {"name": "First", "duration": "01:02"},
            {"name": "   ", "duration": "invalid"},
        ]

        result = _parse_songs(data)

        assert result == [
            SongDTO(name="First", duration=time(minute=1, second=2)),
            SongDTO(name=DEFAULT_NAME, duration=DEFAULT_DURATION),
        ]
        assert all(isinstance(song, SongDTO) for song in result)
    