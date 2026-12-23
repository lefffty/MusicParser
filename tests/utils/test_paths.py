import pytest

from utils.paths import (
    build_image_path,
    build_list_data_path,
    build_object_data_path
)


class TestPaths:
    @pytest.mark.parametrize(
        argnames=["domain", "dump_type"],
        argvalues=[
            ("artists", "list"),
            ("artists", "detail"),
            ("albums", "list"),
            ("albums", "detail"),
        ]
    )
    def test_build_list_data_path(self, domain: str, dump_type: str, tmp_path_factory):
        base_dir = tmp_path_factory.mktemp("data")
        page = 1
        per_page = 10
        expected_result = base_dir / domain / dump_type / f"page={page}&per_page={per_page}.json"

        result = build_list_data_path(base_dir, domain, dump_type, page, per_page)

        assert result == expected_result

    @pytest.mark.parametrize(
        argnames=["domain", "dump_type", "key", "id"],
        argvalues=[
            ("artists", "list", "artist_id", 1),
            ("albums", "detail", "album_id", 1),
        ]
    )
    def test_build_object_data_path(self, domain: str, dump_type: str, key: str, id: int, tmp_path_factory):
        base_dir = tmp_path_factory.mktemp("data")
        expected_result = base_dir / domain / dump_type / f"{key}={id}.json"

        result = build_object_data_path(base_dir, domain, dump_type, key, id)

        assert result == expected_result

    @pytest.mark.parametrize(
        argnames=["entity_name", "image_uri", "expected_filename"],
        argvalues=[
            ("led_zeppelin", "https://i.discogs.com/w0lZw.jpeg", "led_zeppelin.jpeg"),
            ("led_zeppelin", "https://i.discogs.com/w0lZw", "led_zeppelin.jpg"),
        ]
    )
    def test_build_image_path_without_extension(self, entity_name: str, image_uri: str, expected_filename, tmp_path_factory):
        base_dir = tmp_path_factory.mktemp("data")
        expected_result = base_dir / expected_filename

        result = build_image_path(base_dir, entity_name, image_uri)

        assert result == expected_result
