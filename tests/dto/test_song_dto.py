from datetime import time

import pytest

from dto.base import ToDictMixin
from dto.song import DEFAULT_DURATION, DEFAULT_NAME, SongDTO


class TestSongDTO:
    def test_default_values(self):
        dto = SongDTO()

        assert isinstance(dto, ToDictMixin)
        assert dto.name == DEFAULT_NAME == "Неизвестная композиция"
        assert dto.duration == DEFAULT_DURATION == time(hour=0, minute=1, second=0)

    @pytest.mark.parametrize(
        ("duration", "expected_duration"),
        [
            (time(hour=0, minute=0, second=0), "00:00:00"),
            (time(hour=0, minute=1, second=0), "00:01:00"),
            (time(hour=1, minute=2, second=3), "01:02:03"),
            (time(hour=23, minute=59, second=59), "23:59:59"),
        ],
    )
    def test_to_dict_serializes_duration(self, duration, expected_duration):
        dto = SongDTO(name="Song", duration=duration)

        assert dto.to_dict() == {
            "name": "Song",
            "duration": expected_duration,
        }

    def test_to_dict_with_defaults(self):
        assert SongDTO().to_dict() == {
            "name": DEFAULT_NAME,
            "duration": "00:01:00",
        }

    def test_to_dict_returns_a_new_mapping_on_each_call(self):
        dto = SongDTO()

        first = dto.to_dict()
        second = dto.to_dict()

        assert first == second
        assert first is not second
