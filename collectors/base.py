from typing import Protocol

from core.config import DEFAULT_PAGE, PER_PAGE


class Collector(Protocol):
    async def collect(self, page: int = DEFAULT_PAGE, per_page: int = PER_PAGE) -> None:
        ...
        

    async def load(self, batch_size: int = 20) -> int:
        ...
