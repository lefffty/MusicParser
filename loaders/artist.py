import json
import logging
from collections.abc import Sequence
from pathlib import Path
from typing import AsyncIterator, Literal, TypeAlias

import aiofiles

from dto.artist import ArtistDTO
from core.settings import settings
from utils.paths import build_list_data_path
from loaders.base import BaseLoader

Format: TypeAlias = Literal["json", "csv"]

logger = logging.getLogger(__name__)


class ArtistLoader(BaseLoader):
    def __init__(self, path: Path) -> None:
        self._path = path
        self._encoding = "utf-8"

    def check_json_exists(self, domain: str, dump_type: str, page: int | None, per_page: int | None):
        path = build_list_data_path(Path(settings.base_dumps_folder), domain, dump_type, page, per_page)
        if path.exists():
            return True
        return False

    async def dump(self, artists: Sequence[ArtistDTO]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        async with aiofiles.open(self._path, "w", encoding=self._encoding) as f:
            for artist in artists:
                await f.write(json.dumps(artist.to_dict(), ensure_ascii=False) + "\n")
                logger.info("dump artist %s to %s", artist.username, self._path.as_posix())

    async def load(self) -> AsyncIterator[ArtistDTO]:
        if not self._path.exists():
            return
        async with aiofiles.open(self._path, "r", encoding=self._encoding) as f:
            async for line in f:
                line = line.strip()
                if line:
                    yield ArtistDTO.from_dict(json.loads(line))
