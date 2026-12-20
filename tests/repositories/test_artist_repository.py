from unittest.mock import patch
from datetime import date
from collections.abc import MutableMapping

from repositories.artist import ArtistRepository
from dto.artist import Artist

from tests.factories import ArtistFactory


class TestArtistRepository:
    async def test_get_records_count(self, artist_repo: ArtistRepository, artist: ArtistFactory):
        expected = 1

        result = await artist_repo.get_records_count()

        assert expected == result

    async def test_get_by_id_returns_album_instance(self, artist_repo: ArtistRepository, artist: ArtistFactory):
        artist_id: int = artist.id

        result = await artist_repo.get_by_id(artist_id)

        assert result
        assert result.id == artist_id

    async def test_get_by_id_returns_none(self, artist_repo: ArtistRepository):
        album_id = 999_999

        result = await artist_repo.get_by_id(album_id)

        assert not result

    async def test_to_dict_method_was_called_during_album_creation(self, artist_repo: ArtistRepository, artist):
        data = Artist()
        mock_return_value: MutableMapping[str, str | date] = {
            "username": "username", 
            "description": "description", 
            "avatar": "/cover.jpg",
        }

        with patch.object(
            Artist, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            result = await artist_repo.create(data)

            assert result
            assert result.username == mock_return_value["username"]
            assert result.avatar == mock_return_value["avatar"]
            assert result.description == mock_return_value["description"]

            assert mock_to_dict.call_count == 1


    async def test_create(self, artist_repo: ArtistRepository):
        data = Artist()

        result = await artist_repo.create(data)

        assert result
        assert result.id == 1
        assert result.username == data.username
        assert result.avatar == data.avatar
        assert result.description == data.description
        assert await artist_repo.get_records_count() == 1

    async def test_to_dict_method_was_called_n_times_during_bulk_creation(self, artist_repo: ArtistRepository):
        num_of_objects = 1
        data_list = [Artist() for _ in range(num_of_objects)]
        mock_return_value: MutableMapping[str, str | date] = {
            "username": "username", 
            "description": "description", 
            "avatar": "/cover.jpg",
        }

        with patch.object(
            Artist, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            result = await artist_repo.bulk_create(data_list)

            assert result
            assert len(result) == num_of_objects

            assert mock_to_dict.call_count == 1

    async def test_bulk_create(self, artist_repo: ArtistRepository):
        num_of_objects = 2
        data_list = [Artist() for _ in range(num_of_objects)]

        result = await artist_repo.bulk_create(data_list)

        assert result
        assert len(result) == num_of_objects
        assert await artist_repo.get_records_count() == num_of_objects
 