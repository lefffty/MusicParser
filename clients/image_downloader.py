import asyncio
from pathlib import Path

import aiofiles
import aiohttp

from core.config import CHUNK_SIZE


class ImageDownloader:
    def __init__(
        self,
        session: aiohttp.ClientSession,
        semaphore: asyncio.Semaphore,
        chunk_size: int = CHUNK_SIZE,
    ):
        self._session = session
        self._semaphore = semaphore
        self._chunk_size = chunk_size

    async def download(
        self, url: str, dest: Path, *, skip_existing: bool = True
    ) -> Path:
        if skip_existing and dest.exists() and dest.stat().st_size > 0:
            return dest

        async with self._semaphore:
            async with self._session.get(url) as response:
                response.raise_for_status()
                ctype = response.headers.get("Content-Type", "")
                if not ctype.startswith("image/"):
                    raise ValueError(f"Not an image ({ctype}): {url}")

                dest.parent.mkdir(parents=True, exist_ok=True)
                tmp = dest.with_suffix(dest.suffix + ".part")
                async with aiofiles.open(tmp, "wb") as f:
                    async for chunk in response.content.iter_chunked(self._chunk_size):
                        await f.write(chunk)
                tmp.replace(dest)
        return dest
