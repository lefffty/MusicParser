import aiofiles
import logging
import json
from typing import AsyncIterator, Sequence
from pathlib import Path

from dto.album import AlbumDTO
from loaders.base import BaseLoader

logger = logging.getLogger(__name__)


class AlbumLoader(BaseLoader):
    def __init__(self, path: Path, encoding: str = "utf-8") -> None:
        self._path = path
        self._encoding = encoding

    async def dump(self, albums: Sequence[AlbumDTO]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = [album.to_dict() for album in albums]
        async with aiofiles.open(self._path, "w", encoding=self._encoding) as f:
            await f.write(json.dumps(payload, ensure_ascii=False, indent=2))
        logger.info("dumped %s albums to %s", len(payload), self._path.as_posix())

    async def load(self) -> AsyncIterator[AlbumDTO]:
        logger.info("started to load data", extra={"stage": "loading"})
        if not self._path.exists():
            return
        async with aiofiles.open(self._path, "r", encoding=self._encoding) as f:
            raw = await f.read()

        if not raw.strip():
            return

        items = json.loads(raw)

        if not isinstance(items, list):
            raise ValueError(f"Expected JSON array in {self._path}, got {type(items).__name__}")
        for item in items:
            yield AlbumDTO.from_dict(item)
