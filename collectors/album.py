import logging
from pathlib import Path
from typing import Any, List

from sqlalchemy.ext.asyncio import AsyncSession

from repositories.album import AlbumRepository
from repositories.artist import ArtistRepository
from repositories.song import SongRepository
from repositories.genre import GenreRepository
from clients.discogs import DiscogsClient
from clients.image_downloader import ImageDownloader
from dto.album import AlbumDTO
from dto.genre import GenreDTO
from dto.song import SongDTO
from dto.artist import ArtistDTO
from models.album import AlbumsAlbumartist, AlbumsAlbumsong, AlbumsAlbumgenre, AlbumsAlbum
from utils.paths import build_image_path
from core.config import DEFAULT_PAGE, PER_PAGE
from loaders.album import AlbumLoader
from loaders.artist import ArtistLoader

logger = logging.getLogger(__name__)


class AlbumCollector:
    def __init__(
        self,
        session: AsyncSession,
        album_repo: AlbumRepository,
        artist_repo: ArtistRepository,
        genre_repo: GenreRepository,
        song_repo: SongRepository,
        client: DiscogsClient,
        image_downloader: ImageDownloader,
        album_loader: AlbumLoader,
        artist_loader: ArtistLoader,
        covers_images_dir: Path,
        avatars_images_dir: Path,
        default_artist_avatar_path: str,
        default_album_cover_path: str
    ) -> None:
        self._session = session
        self._album_repo = album_repo
        self._artist_repo = artist_repo
        self._song_repo = song_repo
        self._genre_repo = genre_repo
        self._client = client
        self._image_downloader = image_downloader
        self._album_loader = album_loader
        self._artist_loader = artist_loader
        self._covers_images_dir = covers_images_dir
        self._avatars_images_dir = avatars_images_dir
        self._default_artist_avatar_path = default_artist_avatar_path
        self._default_album_cover_path = default_album_cover_path
        self._album_ids: set[int] = set(self._album_loader.load_ids())
        self._artist_ids: set[int] = set(self._artist_loader.load_ids())

    @property
    def collected_artist_ids(self):
        return frozenset(self._artist_ids)

    @property
    def collected_album_ids(self):
        return frozenset(self._album_ids)

    async def collect(self, page: int = DEFAULT_PAGE, per_page: int = PER_PAGE, **kwargs: Any):
        if self._album_loader.check_json_exists("albums", "list", page, per_page):
            logger.info(
                "collecting %s %s data from page %s by %s objects was stopped: dump already exists",
                "albums",
                "list",
                page,
                per_page,
                extra={"stage": "parsing"}
            )
            return
        logger.info("started collecting albums list data", extra={"stage": "parsing"})
        entries = await self._client.fetch_albums(page, per_page, **kwargs)
        good: List[tuple[AlbumDTO, int]] = []
        for (dto, album_id) in entries:
            if isinstance(dto, AlbumDTO) and album_id not in self.collected_album_ids:
                good.append((dto, album_id))
            else:
                logger.info("skipping album with id %d: already in db", album_id)
        bad = [(err, album_id) for err, album_id in entries if isinstance(err, Exception)]
        if good:
            await self._album_loader.dump([dto for dto, _ in good])
            self._album_ids.update([album_id for _, album_id in good])
            self._album_loader.dump_ids(self.collected_album_ids)
        for err, album_id in bad:
            logger.info("failed artist: %s(album_id=%d)", err, album_id, extra={"stage": "parsing"})

    async def collect_single(self, album_id: int) -> None:
        if self._album_loader.check_json_exists("albums", "detail", None, None, album_id):
            logger.info("album %s already collected: %s", album_id, self._album_loader.path)
            return
        data = await self._client.fetch_album(album_id)
        album = AlbumDTO.from_api(data)
        await self._album_loader.dump([album])
        logger.info("collected single artist %s", album.name)
        self._album_ids.add(album_id)
        self._album_loader.dump_ids(self.collected_album_ids)

    async def _process_songs(self, album: AlbumsAlbum, songs: List[SongDTO]) -> int:
        related_songs: List[AlbumsAlbumsong] = []
        for data in songs:
            song = await self._song_repo.create(data)
            logger.info("created new song %s record", song.name)
            related_songs.append(AlbumsAlbumsong(song=song))
        await self._album_repo.add_songs(album, related_songs)
        logger.info(
            "add %d songs for album %s record", len(related_songs), 
            album.name, 
            extra={"stage": "loading"}
        )
        return len(songs)

    async def _process_artists(self, album: AlbumsAlbum, artists: List[ArtistDTO]) -> int:
        related_artists: List[AlbumsAlbumartist] = []
        artists_count = 0
        for data in artists:
            if data.id in self.collected_artist_ids:
                artist = await self._artist_repo.get_by_username(data.username)
            else:
                artist = await self._artist_repo.create(data)
                artists_count += 1
            logger.info(
                "created new artist %s record", artist.username,
                    extra={"stage": "loading"}
            )
            related_artists.append(AlbumsAlbumartist(artist=artist))
        await self._album_repo.add_artists(album, related_artists)
        logger.info(
            "add %d artists for album %s record", len(related_artists), 
            album.name, 
            extra={"stage": "loading"}
        )
        return artists_count

    async def _process_genres(self, album: AlbumsAlbum, genres: List[GenreDTO]) -> int:
        related_genres: List[AlbumsAlbumgenre] = []
        genres_count = 0
        for data in genres:
            genre = await self._genre_repo.get_by_name(data.name)
            if not genre:
                genre = await self._genre_repo.create(data)
                genres_count += 1
                logger.info("created new genre %s record", genre.name, extra={"stage": "loading"})
            related_genres.append(AlbumsAlbumgenre(genre=genre))
        await self._album_repo.add_genres(album, related_genres)
        logger.info(
            "add %d genres for album %s record", 
            len(related_genres),
            album.name, 
            extra={"stage": "loading"}
        )
        return genres_count

    async def load(self) -> tuple[int, int, int, int]:
        logger.info("started loading data", extra={"stage": "loading"})
        total_albums = 0
        total_artists = 0
        total_genres = 0
        total_songs = 0

        async for dto in self._album_loader.load():
            async with self._session.begin():
                album = await self._album_repo.create(dto)
                total_albums += 1
                logger.info("created new album %s record", album.name, extra={"stage": "loading"})
                total_artists += await self._process_artists(album, dto.artists)
                total_songs += await self._process_songs(album, dto.songs)
                total_genres += await self._process_genres(album, dto.genres)
        
        return total_albums, total_artists, total_genres, total_songs

    async def download_covers(self) -> int:
        total = 0
        async for album in self._album_loader.load():
            if album.cover != self._default_album_cover_path:
                logger.info("starting downloading cover for album %s from %s", album.name, album.cover)
                dest = build_image_path(self._covers_images_dir, album.name, album.image.uri)
                if dest.exists():
                    logger.info("cover for album %s was downloaded earlier", album.name)
                    continue
                try:
                    await self._image_downloader.download(album.image.uri, dest)
                    logger.info("download image for artist %s", album.name)
                    total += 1
                except Exception as exc:
                    logger.warning("image failed %s: %s", album.image.uri, exc)
        return total

    async def download_avatars(self) -> int:
        total = 0
        async for album in self._album_loader.load():
            artists = album.artists
            for artist in artists:
                if artist.avatar != self._default_artist_avatar_path:
                    logger.info("starting downloading image for artist %s from %s", artist.username, artist.avatar)
                    dest = build_image_path(self._avatars_images_dir, artist.username, artist.image.uri)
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
