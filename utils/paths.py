from pathlib import Path
from urllib.parse import urlparse

from core.enums import Domain, DumpType
from utils.filename import sanitize_filename


def build_ids_data_path(
    base_dir: Path,
    domain: Domain,
):
    return base_dir / domain / "ids.json"


def build_list_data_path(
    base_dir: Path,
    domain: Domain,
    dump_type: DumpType,
    page: int,
    per_page: int
) -> Path:
    folder = base_dir / domain / dump_type
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"page={page}&per_page={per_page}.json"


def build_object_data_path(
    base_dir: Path,
    domain: Domain,
    dump_type: DumpType,
    id: int
) -> Path:
    folder = base_dir / domain / dump_type
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"{id}.json"


def build_image_path(
    base_dir: Path,
    entity_name: str,
    image_uri: str,
) -> Path:
    ext = Path(urlparse(image_uri).path).suffix.lower() or ".jpg"
    safe = sanitize_filename(entity_name)
    return base_dir / f"{safe}{ext}"
