from collections.abc import MutableMapping
from datetime import date
from unittest.mock import patch
from random import randint
from typing import List

from dto.artist import ArtistDTO
from repositories.artist import ArtistRepository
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
        data = ArtistDTO()
        mock_return_value: MutableMapping[str, str | date] = {
            "username": "username", 
            "description": "description", 
            "avatar": "/cover.jpg",
        }

        with patch.object(
            ArtistDTO, 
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
        data = ArtistDTO()

        result = await artist_repo.create(data)

        assert result
        assert result.id is not None
        assert isinstance(result.id, int)
        assert result.username == data.username
        assert result.avatar == data.avatar
        assert result.description == data.description
        assert await artist_repo.get_records_count() == 1

    async def test_to_dict_method_was_called_n_times_during_bulk_creation(self, artist_repo: ArtistRepository):
        num_of_objects = 1
        data_list = [ArtistDTO() for _ in range(num_of_objects)]
        mock_return_value: MutableMapping[str, str | date] = {
            "username": "username", 
            "description": "description", 
            "avatar": "/cover.jpg",
        }

        with patch.object(
            ArtistDTO, 
            "to_dict", 
            return_value=mock_return_value,
        ) as mock_to_dict:
            await artist_repo.bulk_create(data_list)

            assert mock_to_dict.call_count == 1

    async def test_bulk_create(self, artist_repo: ArtistRepository):
        num_of_objects = 2
        data_list: List[ArtistDTO] = []
        for _ in range(num_of_objects):
            data_list.append(ArtistDTO(username=f"{randint(1, 1_000_000)}_artist"))

        await artist_repo.bulk_create(data_list)

        assert await artist_repo.get_records_count() == num_of_objects

    async def test_get_by_username_returns_none_if_artist_does_not_exists(self, artist_repo: ArtistRepository):
        result = await artist_repo.get_by_username("test")

        assert result is None

    async def test_get_by_username_returns_artist(self, artist_repo: ArtistRepository, artist: ArtistFactory):
        result = await artist_repo.get_by_username("test_username")

        assert result
