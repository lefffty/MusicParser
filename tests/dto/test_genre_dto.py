import pytest

from dto.base import ToDictMixin
from dto.genre import DEFAULT_DESCRIPTION, DEFAULT_TITLE, GenreDTO


class TestGenreDTO:
    def test_default_values(self):
        dto = GenreDTO()

        assert isinstance(dto, ToDictMixin)
        assert dto.name == DEFAULT_TITLE == "Неизвестный жанр"
        assert dto.description == DEFAULT_DESCRIPTION == "Описания пока нет."

    def test_to_dict(self):
        dto = GenreDTO(name="Rock", description="Guitar music")

        assert dto.to_dict() == {"name": "Rock", "description": "Guitar music"}

    def test_to_dict_with_defaults(self):
        assert GenreDTO().to_dict() == {
            "name": DEFAULT_TITLE,
            "description": DEFAULT_DESCRIPTION,
        }

    def test_from_dict(self):
        data = {"name": "Rock", "description": "Guitar music"}

        result = GenreDTO.from_dict(data)

        assert result == GenreDTO(name="Rock", description="Guitar music")

    @pytest.mark.parametrize(
        ("data", "expected"),
        [
            ({"name": "Rock"}, GenreDTO(name="Rock")),
            ({"description": "Guitar music"}, GenreDTO(description="Guitar music")),
            ({"name": "Rock", "extra": "ignored"}, GenreDTO(name="Rock")),
        ],
    )
    def test_from_dict_uses_defaults_for_missing_fields(self, data, expected):
        assert GenreDTO.from_dict(data) == expected

    @pytest.mark.parametrize(
        "data",
        [
            {},
            {"name": None, "description": None},
            {"name": "", "description": ""},
        ],
    )
    def test_from_dict_replaces_empty_values_with_defaults(self, data):
        assert GenreDTO.from_dict(data) == GenreDTO()
