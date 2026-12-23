import asyncio
import json
import logging
import random
from collections.abc import MutableMapping, Sequence
from http import HTTPStatus
from typing import Any, Generator, Literal, TypeAlias

import aiohttp

from core.config import (BACKOFF_5XX, BACKOFF_429, DEFAULT_PAGE, PER_PAGE,
                         RATE_LIMITED, RETRYABLE_5XX)
from dto.artist import ArtistDTO
from dto.album import AlbumDTO

Type: TypeAlias = Literal["release", "master", "artist"]

logger = logging.getLogger(__name__)


class DiscogsClient:
    def __init__(self, session: aiohttp.ClientSession, semaphore: asyncio.Semaphore, proxy: str | None = None) -> None:
        self._session = session
        self._semaphore = semaphore
        self._proxy = proxy

    def _parse_retry_after(self, value: str | None) -> float | None:
        if value and value.isdigit():
            return float(value)
        return None

    async def _fetch_url(self, url: str, params: MutableMapping[str, str | int] | None = None, n_retries: int = 3, is_image: bool = False) -> aiohttp.StreamReader | Any | None:
        for attempt in range(n_retries):
            try:
                async with self._semaphore:
                    async with self._session.get(url, proxy=self._proxy, params=params) as response:
                        if response.status == HTTPStatus.OK:
                            logger.info("data from %s with params %s was successfully fetched for retry %s", response.url, json.dumps(params), attempt)
                            if is_image:
                                return response.content
                            return await response.json()

                        if response.status == RATE_LIMITED:
                            if attempt < n_retries - 1:
                                retry_after = self._parse_retry_after(response.headers.get("Retry-After"))
                                delay = retry_after or BACKOFF_429[min(attempt, len(BACKOFF_429) - 1)]
                                delay += random.uniform(0, 0.5)
                                logger.info("429 for %s, retry in %.1fs", url, delay)
                                await asyncio.sleep(delay)
                                continue
                            logger.info("exhausted 429 retries for %s", url)
                            return None

                        if response.status in RETRYABLE_5XX:
                            if attempt < n_retries - 1:
                                delay = BACKOFF_5XX[min(attempt, len(BACKOFF_5XX) - 1)]
                                delay += random.uniform(0, 0.5)
                                logger.info("5xx %s for %s, retry in %.1fs", response.status, url, delay)
                                await asyncio.sleep(delay)
                                continue
                            logger.info("exhausted 5xx retries for %s", url)
                            return None

                        logger.warning("unretryable error %s for %s", response.status, url)
                        return None
            except (aiohttp.ClientError, asyncio.TimeoutError):
                if attempt == n_retries - 1:
                    logger.error("exhausted retries for %s", url)
                    return None

                delay = BACKOFF_5XX[min(attempt, len(BACKOFF_5XX) - 1)]
                delay += random.uniform(0, 0.5)                
                logger.info("expection error for %s, retry in %.1fs", url, delay)
                await asyncio.sleep(delay)

        return None

    async def _fetch_search(self, type: Type, page: int = DEFAULT_PAGE, per_page: int = PER_PAGE, **kwargs: Any):
        params: MutableMapping[str, str | int] = {"page": page, "type": type, "per_page": per_page, **kwargs}
        url = "https://api.discogs.com/database/search"
        results = await self._fetch_url(url, params)
        return results

    async def fetch_artists(
        self, 
        page: int = DEFAULT_PAGE, 
        per_page: int = PER_PAGE, 
        **kwargs: Any
    ) -> Sequence[ArtistDTO | type[Exception]]:
        results = await self._fetch_search("artist", page, per_page, **kwargs)
        artist_ids: Generator[Sequence[int] | Any, None, None] = (data["id"] for data in results["results"])
        tasks = [self.fetch_artist(artist_id) for artist_id in artist_ids]
        detail_results = await asyncio.gather(*tasks, return_exceptions=True)
        return [
            ArtistDTO.from_api(data) if not isinstance(data, Exception) else Exception
            for data in detail_results
        ]

    async def fetch_artist(self, artist_id: int, **kwargs: Any) -> Any:
        params: MutableMapping[str, str | int] = {**kwargs}
        url = f"https://api.discogs.com/artists/{artist_id}"
        return await self._fetch_url(url, params)

    async def fetch_albums(self, page: int = DEFAULT_PAGE, per_page: int = PER_PAGE, **kwargs: Any) -> Sequence[AlbumDTO | type[Exception]]:
        results = await self._fetch_search("release", page, per_page, **kwargs)
        album_ids: Generator[Sequence[int]] = (data["master_id"] for data in results["results"])
        tasks = [self.fetch_album(album_id) for album_id in album_ids]
        detail_results = await asyncio.gather(*tasks, return_exceptions=True)
        logger.info("fetched first artist detail data: %s", json.dumps(detail_results[0]), extra={"stage": "parsing"})
        return [
            AlbumDTO.from_api(data) if not isinstance(data, Exception) else Exception
            for data in detail_results
        ]

    async def fetch_album(self, album_id: int, **kwargs: Any) -> Any:
        params: MutableMapping[str, str | int] = {**kwargs}
        url = f"https://api.discogs.com/masters/{album_id}"
        return await self._fetch_url(url, params)
