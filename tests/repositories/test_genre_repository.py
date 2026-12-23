from collections.abc import MutableMapping
from datetime import date
from unittest.mock import patch

from dto.genre import GenreDTO
from repositories.genre import GenreRepository
from tests.factories import ArtistFactory


class TestGenreRepository:
    async def test_get_records_count(self, genre_repo: GenreRepository, genre: ArtistFactory):
        expected = 1

        result = await genre_repo.get_records_count()

        assert expected == result

    async def test_get_by_id_returns_album_instance(self, genre_repo: GenreRepository, genre: ArtistFactory):
        genre_id: int = genre.id

        result = await genre_repo.get_by_id(genre_id)

        assert result
        assert result.id == genre_id

    async def test_get_by_id_returns_none(self, genre_repo: GenreRepository):
        album_id = 999_999

        result = await genre_repo.get_by_id(album_id)

        assert not result

    async def test_to_dict_method_was_called_during_album_creation(self, genre_repo: GenreRepository, genre):
        data = GenreDTO()
        mock_return_value: MutableMapping[str, str | date] = {
            "name": "username", 
            "description": "description", 
        }

        with patch.object(
            GenreDTO, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            result = await genre_repo.create(data)

            assert result
            assert result.name == mock_return_value["name"]
            assert result.description == mock_return_value["description"]

            assert mock_to_dict.call_count == 1


    async def test_create(self, genre_repo: GenreRepository):
        data = GenreDTO()

        result = await genre_repo.create(data)

        assert result
        assert result.id is not None
        assert isinstance(result.id, int)
        assert result.name == data.name
        assert result.description == data.description
        assert await genre_repo.get_records_count() == 1

    async def test_to_dict_method_was_called_n_times_during_bulk_creation(self, genre_repo: GenreRepository):
        num_of_objects = 1
        data_list = [GenreDTO() for _ in range(num_of_objects)]
        mock_return_value: MutableMapping[str, str | date] = {
            "name": "username", 
            "description": "description", 
        }

        with patch.object(
            GenreDTO, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            result = await genre_repo.bulk_create(data_list)

            assert result
            assert len(result) == num_of_objects

            assert mock_to_dict.call_count == 1

    async def test_bulk_create(self, genre_repo: GenreRepository):
        num_of_objects = 1
        data_list = [GenreDTO() for _ in range(num_of_objects)]

        result = await genre_repo.bulk_create(data_list)

        assert result
        assert len(result) == num_of_objects
        assert await genre_repo.get_records_count() == num_of_objects
 