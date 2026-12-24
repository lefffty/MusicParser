import logging
from pathlib import Path
from typing import Any, List

from clients.discogs import DiscogsClient
from clients.image_downloader import ImageDownloader
from collectors.base import Collector
from core.config import DEFAULT_PAGE, PER_PAGE
from core.settings import settings
from dto.artist import ArtistDTO
from loaders.artist import ArtistLoader
from repositories.artist import ArtistRepository
from utils.paths import build_image_path

logger = logging.getLogger(__name__)


class ArtistCollector(Collector):
    def __init__(
        self, 
        client: DiscogsClient, 
        loader: ArtistLoader, 
        artist_repo: ArtistRepository,
        image_downloader: ImageDownloader,
        images_dir: Path,
    ) -> None:
        self._client = client
        self._loader = loader
        self._artist_repo = artist_repo
        self._image_downloader = image_downloader
        self._images_dir = images_dir
        self._artist_ids: set[int] = set(self._loader.load_ids())

    @property
    def collected_artist_ids(self) -> frozenset[int]:
        return frozenset(self._artist_ids)

    async def collect(
        self, 
        page: int = DEFAULT_PAGE,
        per_page: int = PER_PAGE,
        **kwargs: Any
    ) -> None:
        if self._loader.check_json_exists("artists", "list", page, per_page):
            logger.info(
                "collecting %s %s data from page %s by %s objects was stopped: dump already exists",
                "artists",
                "list",
                page,
                per_page
            )
            return
        entries = await self._client.fetch_artists(page, per_page, **kwargs)
        logger.info("finished fetching %s %s data from page %s by %s objects", "artists", "list", page, per_page)
        good = [(dto, artist_id) for dto, artist_id in entries if isinstance(dto, ArtistDTO)]
        bad = [(err, artist_id) for err, artist_id in entries if isinstance(err, Exception)]
        if good:
            await self._loader.dump([dto for dto, _ in good])
            self._artist_ids.update([artist_id for _, artist_id in good])
            self._loader.dump_ids(self.collected_artist_ids)
        for err, artist_id in bad:
            logger.info("failed artist: %s(album_id=%d)", err, artist_id, extra={"stage": "parsing"})

    async def collect_single(self, artist_id: int) -> None:
        if self._loader.check_json_exists("artists", "detail", None, None, artist_id):
            logger.info("artist %s already collected: %s", artist_id, self._loader.path)
            return
        data = await self._client.fetch_artist(artist_id)
        artist = ArtistDTO.from_api(data)
        await self._loader.dump([artist])
        logger.info("collected single artist %s", artist.username)
        self._artist_ids.add(artist_id)
        self._loader.dump_ids(self.collected_artist_ids)

    async def load(self, batch_size: int = 20):
        count = 0
        batch: List[ArtistDTO] = []
        async for dto in self._loader.load():
            batch.append(dto)
            if len(batch) >= batch_size:
                await self._artist_repo.bulk_create(batch)
                count += len(batch)
                batch.clear()
        if batch:
            await self._artist_repo.bulk_create(batch)
            count += len(batch)
            batch.clear()
        return count

    async def download_images(self) -> int:
        total = 0
        async for artist in self._loader.load():
            if artist.avatar != settings.default_artist_avatar_path:
                    logger.info("starting downloading image for artist %s from %s", artist.username, artist.avatar)
                    dest = build_image_path(self._images_dir, artist.username, artist.image.uri)
                    if dest.exists():
                        logger.info("image for artist %s was downloaded earlier", artist.username)
                        continue
                    try:
                        await self._image_downloader.download(artist.image.uri, dest)
                        logger.info("download image for artist %s", artist.username)
                        total += 1
                    except Exception as exc:
                        logger.warning("image failed %s: %s", artist.image.uri, exc)
        return total
