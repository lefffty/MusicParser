from collections.abc import MutableMapping
from datetime import time
from unittest.mock import patch

from dto.song import SongDTO
from repositories.song import SongRepository
from tests.factories import SongFactory


class TestSongRepository:
    async def test_get_records_count(self, song_repo: SongRepository, song: SongFactory):
        expected = 1

        result = await song_repo.get_records_count()

        assert expected == result

    async def test_get_by_id_returns_album_instance(self, song_repo: SongRepository, song: SongFactory):
        song_id: int = song.id

        result = await song_repo.get_by_id(song_id)

        assert result
        assert result.id == song_id

    async def test_get_by_id_returns_none(self, song_repo: SongRepository):
        song_id = 999_999

        result = await song_repo.get_by_id(song_id)

        assert not result

    async def test_to_dict_method_was_called_during_album_creation(self, song_repo: SongRepository, song):
        data = SongDTO()
        mock_return_value: MutableMapping[str, str | time] = {
            "name": "album", 
            "duration": time(0, 1, 0).isoformat(), 
        }

        with patch.object(
            SongDTO, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            result = await song_repo.create(data)

            assert result
            assert result.name == mock_return_value["name"]
            assert result.duration == mock_return_value["duration"]

            assert mock_to_dict.call_count == 1

    async def test_create(self, song_repo: SongRepository):
        data = SongDTO()

        result = await song_repo.create(data)

        assert result
        assert result.id is not None
        assert isinstance(result.id, int)
        assert result.name == data.name
        assert result.duration == data.duration
        assert await song_repo.get_records_count() == 1

    async def test_to_dict_method_was_called_n_times_during_bulk_creation(self, song_repo: SongRepository):
        num_of_objects = 2
        data_list = [SongDTO() for _ in range(num_of_objects)]

        with patch.object(
            SongDTO, 
            "to_dict", 
            side_effect=lambda: {
                "name": "album",
                "duration": time(0, 1, 0).isoformat(),
            },
        ) as mock_to_dict:
            result = await song_repo.bulk_create(data_list)

            assert result
            assert len(result) == num_of_objects

            assert mock_to_dict.call_count == 2

    async def test_bulk_create(self, song_repo: SongRepository):
        num_of_objects = 10
        data_list = [SongDTO() for _ in range(num_of_objects)]

        result = await song_repo.bulk_create(data_list)

        assert result
        assert len(result) == num_of_objects
        assert await song_repo.get_records_count() == num_of_objects
