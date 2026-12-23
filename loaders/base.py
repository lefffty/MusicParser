from collections.abc import Sequence
from typing import AsyncIterator, Protocol, Any
from pathlib import Path

from core.settings import settings
from core.enums import Domain, DumpType
from utils.paths import build_list_data_path, build_object_data_path


class BaseLoader(Protocol):
    def check_json_exists(
        self, 
        domain: Domain, 
        dump_type: DumpType, 
        page: int | None, 
        per_page: int | None, 
        object_id: int | None = None
    ):
        if dump_type == "list":
            path = build_list_data_path(Path(settings.base_dumps_folder), domain, dump_type, page, per_page)
        else:
            path = build_object_data_path(Path(settings.base_dumps_folder), domain, dump_type, object_id)
        if path.exists():
            return True
        return False

    async def dump(self, instances: Sequence[Any]) -> None:
        ...

    async def load(self) -> AsyncIterator[Any]:
        ...
