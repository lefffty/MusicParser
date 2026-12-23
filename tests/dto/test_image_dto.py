import pytest

from dto.image import ImageDTO


class TestImageDTO:
    def test_constructor_and_to_dict(self):
        dto = ImageDTO(username="Queen", uri="https://cdn.example/queen.png")

        assert dto.username == "Queen"
        assert dto.uri == "https://cdn.example/queen.png"
        assert dto.to_dict() == {
            "username": "Queen",
            "uri": "https://cdn.example/queen.png",
        }

    def test_from_dict(self):
        data = {"username": "Queen", "uri": "https://cdn.example/queen.png"}

        result = ImageDTO.from_dict(data)

        assert isinstance(result, ImageDTO)
        assert result == ImageDTO(username="Queen", uri="https://cdn.example/queen.png")

    @pytest.mark.parametrize("missing_key", ["username", "uri"])
    def test_from_dict_requires_username_and_uri(self, missing_key):
        data = {"username": "Queen", "uri": "https://cdn.example/queen.png"}
        del data[missing_key]

        with pytest.raises(KeyError, match=missing_key):
            ImageDTO.from_dict(data)
