import aiofiles
import logging
import json
from typing import AsyncIterator, List, Any
from pathlib import Path

from dto.album import AlbumDTO
from loaders.base import BaseLoader

logger = logging.getLogger(__name__)


class AlbumLoader(BaseLoader):
    def __init__(self, path: Path, ids_path: Path, encoding: str = "utf-8") -> None:
        self._encoding = encoding
        self._path = path
        self._ids_path = ids_path
        if not self._ids_path.exists():
            self._ids_path.touch(exist_ok=True)

    @property
    def path(self):
        return self._path

    async def dump(self, albums: List[AlbumDTO]) -> None:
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
        logger.info("number of instances: %d", len(items))

        if not isinstance(items, list):
            raise ValueError(f"Expected JSON array in {self._path}, got {type(items).__name__}")
        for item in items:
            yield AlbumDTO.from_dict(item)

    def load_ids(self) -> List[int]:
        ids: List[int] = []
        with open(self._ids_path, "r", encoding="utf-8") as file:
            try:
                raw = file.read()

                items: List[int] | Any = json.loads(raw)

                if not isinstance(items, list):
                    raise ValueError(f"expected JSON array in {self._ids_path}, got {type(items).__name__}")

                ids.extend(items)
            except json.JSONDecodeError as e:
                logger.error("JSONDecodeError happened during reading JSON ids file: %s", str(e))
                return []
        logger.info("master ids was successfully collected from ids JSON file: %s", str(self._ids_path))
        return ids

    def dump_ids(self, ids: frozenset[int]) -> None:
        with open(self._ids_path, "w", encoding="utf-8") as file:
            json.dump(list(ids), file)
        logger.info("%d album ids was dumped into file %s", len(ids), str(self._ids_path))
