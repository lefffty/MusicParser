from pathlib import Path
from urllib.parse import urlparse


def build_list_data_path(
    base_dir: Path,
    domain: str,
    dump_type: str,
    page: int,
    per_page: int
) -> Path:
    folder = base_dir / domain / dump_type
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"page={page}&per_page={per_page}.json"


def build_object_data_path(
    base_dir: Path,
    domain: str,
    dump_type: str,
    key: str,
    id: int
) -> Path:
    folder = base_dir / domain / dump_type
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"{key}={id}.json"


def build_image_path(
    base_dir: Path,
    entity_name: str,
    image_uri: str,
) -> Path:
    ext = Path(urlparse(image_uri).path).suffix.lower()
    if not ext:
        ext = ".jpg"
    return base_dir / f"{entity_name}{ext}"
