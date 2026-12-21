from collections.abc import Sequence
from typing import AsyncIterator, Protocol

from dto.artist import ArtistDTO


class BaseLoader(Protocol):
    async def dump(self, artists: Sequence[ArtistDTO]) -> None:
        ...

    async def load(self) -> AsyncIterator[ArtistDTO]:
        ...
