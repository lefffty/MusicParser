from pathlib import Path

import pytest

from core.settings import settings
from dto.artist import DEFAULT_DESCRIPTION, UNKNOWN_ARTIST, ArtistDTO
from dto.image import ImageDTO


class TestArtistDTO:
    def test_default_values(self):
        dto = ArtistDTO()

        assert isinstance(dto.id, int)
        assert dto.avatar == settings.default_artist_avatar_path
        assert dto.description == DEFAULT_DESCRIPTION == "Описания нет"
        assert dto.username == UNKNOWN_ARTIST == "Неизвестный исполнитель"
        assert dto.image is None

    def test_to_dict_with_image(self):
        dto = ArtistDTO(
            id=42,
            avatar="avatars/queen.png",
            description="British rock band",
            username="Queen",
            image=ImageDTO(username="Queen", uri="https://cdn.example/queen.png"),
        )

        assert dto.to_dict() == {
            "id": 42,
            "username": "Queen",
            "avatar": "avatars/queen.png",
            "description": "British rock band",
            "image": {
                "username": "Queen",
                "uri": "https://cdn.example/queen.png",
            },
        }

    def test_to_dict_without_image(self):
        dto = ArtistDTO(id=42)
        result = dto.to_dict()

        assert result == {
            "id": 42,
            "username": UNKNOWN_ARTIST,
            "avatar": settings.default_artist_avatar_path,
            "description": DEFAULT_DESCRIPTION,
            "image": None,
        }

    def test_from_dict_builds_artist_from_file_data(self):
        data = {
            "id": 42,
            "username": "Queen",
            "avatar": "avatars/queen.png",
            "description": "British rock band",
            "image": {"username": "Queen", "uri": "https://cdn.example/queen.png"},
        }

        result = ArtistDTO.from_dict(data)

        assert result == ArtistDTO(
            id=42,
            username="Queen",
            avatar="avatars/queen.png",
            description="British rock band",
            image=ImageDTO(username="Queen", uri="https://cdn.example/queen.png"),
        )

    @pytest.mark.parametrize(
        ("data", "expected_username"),
        [
            ({"id": 1, "name": "Queen"}, "Queen"),
            ({"id": 1, "username": "", "name": "Queen"}, "Queen"),
            ({"id": 1, "username": None, "name": "Queen"}, "Queen"),
            ({"id": 1, "username": "Queen", "name": "Other"}, "Queen"),
        ],
    )
    def test_from_dict_uses_username_or_name(self, data, expected_username):
        result = ArtistDTO.from_dict(data)

        assert result.id == 1
        assert result.username == expected_username
        assert result.avatar == settings.default_artist_avatar_path
        assert result.description == DEFAULT_DESCRIPTION
        assert result.image is None

    def test_from_dict_uses_default_avatar_and_description_when_missing(self):
        result = ArtistDTO.from_dict({"id": 1, "name": "Queen"})

        assert result == ArtistDTO(id=1, username="Queen")

    @pytest.mark.parametrize(
        ("thumbnail_url", "expected_filename"),
        [
            ("https://cdn.example/queen.png?size=large", "Queen.png"),
            ("https://cdn.example/images/queen", "Queen"),
        ],
    )
    def test_from_dict_artist_false_builds_avatar_from_thumbnail_url(
        self,
        monkeypatch,
        thumbnail_url,
        expected_filename,
    ):
        avatars_folder = Path("test_assets") / "artist_avatars"
        monkeypatch.setattr(settings, "artist_avatars_folder", str(avatars_folder))
        data = {"id": 7, "name": "Queen", "thumbnail_url": thumbnail_url}

        result = ArtistDTO.from_dict(data, from_artist=False)

        assert result.id == 7
        assert result.username == "Queen"
        assert result.avatar == (avatars_folder / expected_filename).as_posix()
        assert result.description == DEFAULT_DESCRIPTION
        assert result.image == ImageDTO(username="Queen", uri=thumbnail_url)

    def test_from_api_with_images_and_multiline_profile(self, monkeypatch):
        avatars_folder = Path("test_assets") / "artist_avatars"
        monkeypatch.setattr(settings, "artist_avatars_folder", str(avatars_folder))
        image_url = "https://cdn.example/queen.webp?size=large"
        data = {
            "id": 42,
            "name": "Queen",
            "profile": "  Line one\nLine two\r\nLine three  ",
            "images": [
                {"resource_url": image_url},
                {"resource_url": "https://cdn.example/ignored.jpg"},
            ],
        }

        result = ArtistDTO.from_api(data)

        assert result == ArtistDTO(
            id=42,
            username="Queen",
            avatar=(avatars_folder / "Queen.webp").as_posix(),
            description="Line oneLine twoLine three",
            image=ImageDTO(username="Queen", uri=image_url),
        )

    def test_from_api_without_images_uses_default_avatar(self, monkeypatch):
        monkeypatch.setattr(settings, "default_artist_avatar_path", "defaults/artist.png")
        data = {"id": 1, "name": "Queen", "profile": "  British rock band  ", "images": []}

        result = ArtistDTO.from_api(data)

        assert result.id == 1
        assert result.username == "Queen"
        assert result.avatar == Path("defaults/artist.png").as_posix()
        assert result.description == "British rock band"
        assert result.image is None

    def test_from_api_uses_images_key_default_when_it_is_missing(self, monkeypatch):
        monkeypatch.setattr(settings, "default_artist_avatar_path", "defaults/artist.png")

        result = ArtistDTO.from_api({"id": 1, "name": "Queen", "profile": "Profile"})

        assert result.id == 1
        assert result.avatar == "defaults/artist.png"
        assert result.image is None