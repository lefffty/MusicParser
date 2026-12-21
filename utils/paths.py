from pathlib import Path
from urllib.parse import urlparse


def build_data_path(
    base_dir: Path,
    domain: str,
    dump_type: str,
    page: int,
    per_page: int
) -> Path:
    folder = base_dir / domain / dump_type
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"page={page}_per_page={per_page}.json"


def build_image_path(
    base_dir: Path,
    entity_name: str,
    image_uri: str,
) -> Path:
    ext = Path(urlparse(image_uri).path).suffix.lower()
    if not ext:
        ext = ".jpg"
    return base_dir / f"{entity_name}{ext}"
