import json
import logging
from pathlib import Path
from typing import AsyncIterator, Literal, TypeAlias, List, Any

import aiofiles

from dto.artist import ArtistDTO
from loaders.base import BaseLoader

Format: TypeAlias = Literal["json", "csv"]

logger = logging.getLogger(__name__)


class ArtistLoader(BaseLoader):
    def __init__(self, path: Path, ids_path: Path, encoding: str = "utf-8") -> None:
        self._path = path
        self._encoding = encoding
        self._ids_path = ids_path
        if not self._ids_path.exists():
            self._ids_path.touch(exist_ok=True)

    @property
    def path(self):
        return self._path

    async def dump(self, artists: List[ArtistDTO]) -> None:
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
