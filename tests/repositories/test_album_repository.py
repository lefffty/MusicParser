from collections.abc import MutableMapping
from datetime import date
from unittest.mock import patch

from dto.album import AlbumDTO
from repositories.album import AlbumRepository
from tests.factories import AlbumFactory


class TestAlbumRepository:
    async def test_get_records_count(self, album_repo: AlbumRepository, album: AlbumFactory):
        expected = 1

        result = await album_repo.get_records_count()

        assert expected == result

    async def test_get_by_id_returns_album_instance(self, album_repo: AlbumRepository, album: AlbumFactory):
        album_id: int = album.id

        result = await album_repo.get_by_id(album_id)

        assert result
        assert result.id == album_id

    async def test_get_by_id_returns_none(self, album_repo: AlbumRepository):
        album_id = 999_999

        result = await album_repo.get_by_id(album_id)

        assert not result

    async def test_to_dict_method_was_called_during_album_creation(self, album_repo: AlbumRepository, album):
        data = AlbumDTO()
        mock_return_value: MutableMapping[str, str | date] = {
            "name": "album", 
            "publication_date": date(1970, 1, 1), 
            "cover": "/cover.jpg"
        }

        with patch.object(
            AlbumDTO, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            result = await album_repo.create(data)

            assert result
            assert result.name == mock_return_value["name"]
            assert result.publication_date == mock_return_value["publication_date"]
            assert result.cover == mock_return_value["cover"]

            assert mock_to_dict.call_count == 1


    async def test_create(self, album_repo: AlbumRepository):
        data = AlbumDTO()

        result = await album_repo.create(data)

        assert result
        assert result.id == 1
        assert result.name == data.name
        assert result.cover == data.cover_path
        assert result.publication_date == data.publication_date
        assert await album_repo.get_records_count() == 1

    async def test_to_dict_method_was_called_n_times_during_bulk_creation(self, album_repo: AlbumRepository):
        num_of_objects = 2
        data_list = [AlbumDTO() for _ in range(num_of_objects)]
        mock_return_value: MutableMapping[str, str | date] = {
            "name": "album", 
            "publication_date": date(1970, 1, 1), 
            "cover": "/cover.jpg",
        }

        with patch.object(
            AlbumDTO, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            result = await album_repo.bulk_create(data_list)

            assert result
            assert len(result) == num_of_objects

            assert mock_to_dict.call_count == 2

    async def test_bulk_create(self, album_repo: AlbumRepository):
        num_of_objects = 10
        data_list = [AlbumDTO() for _ in range(num_of_objects)]

        result = await album_repo.bulk_create(data_list)

        assert result
        assert len(result) == num_of_objects
        assert await album_repo.get_records_count() == num_of_objects
