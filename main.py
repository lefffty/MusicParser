import json
import logging
import aiohttp
import asyncio
from pathlib import Path
from time import perf_counter
from collections import defaultdict

from nicegui import app, ui

from core.settings import settings
from core.setup_logging import setup_logging
from core.config import N_CONCURRENT, TIMEOUT, API_HEADERS, CDN_HEADERS
from core.enums import PER_PAGES, Genres
from db.session import get_session
from collectors.artist import ArtistCollector
from collectors.album import AlbumCollector
from repositories.artist import ArtistRepository
from repositories.album import AlbumRepository
from repositories.genre import GenreRepository
from repositories.song import SongRepository
from clients.discogs import DiscogsClient
from clients.image_downloader import ImageDownloader
from loaders.artist import ArtistLoader
from loaders.album import AlbumLoader
from utils.paths import build_list_data_path, build_object_data_path, build_ids_data_path
from dto.artist import ArtistDTO
from dto.album import AlbumDTO

logger = logging.getLogger(__name__)

_avatars_dir = Path(settings.artist_avatars_folder)
if _avatars_dir.exists():
    app.add_static_files('/avatars', _avatars_dir)
else:
    logger.warning("Avatars folder does not exist: %s", _avatars_dir)


_covers_dir = Path(settings.album_covers_folder)
if _covers_dir.exists():
    app.add_static_files("/covers", _covers_dir)
else:
    logger.warning("Covers folder does not exist: %s", _covers_dir)


async def _run_artists_parse(
    mode: str, page: int, per_page: int, artist_id: int | None
) -> str:
    timeout = aiohttp.ClientTimeout(TIMEOUT)
    semaphore = asyncio.Semaphore(N_CONCURRENT)

    async with (
        aiohttp.ClientSession(headers=API_HEADERS, timeout=timeout) as api_session,
        aiohttp.ClientSession(headers=CDN_HEADERS, timeout=timeout) as cdn_session,
        get_session() as db,
    ):
        client = DiscogsClient(api_session, semaphore)
        image_downloader = ImageDownloader(cdn_session, semaphore)
        repository = ArtistRepository(db)
        images_dir = Path(settings.artist_avatars_folder)
        artist_ids_path = build_ids_data_path(Path(settings.base_dumps_folder), "artists")

        if mode == "list":
            path = build_list_data_path(
                Path(settings.base_dumps_folder), "artists", "list", page, per_page
            )
            loader = ArtistLoader(path, artist_ids_path)
            collector = ArtistCollector(
                client, loader, repository, image_downloader, images_dir
            )
            await collector.collect(page=page, per_page=per_page)
            images = await collector.download_images()
            count = await collector.load()
            return f"Список (стр. {page}, {per_page} эл.): в БД {count}, аватаров {images}"
        else:
            detail_path = build_object_data_path(Path(settings.base_dumps_folder), "artists", "detail", "artist_id", artist_id)
            loader = ArtistLoader(detail_path, artist_ids_path)
            collector = ArtistCollector(
                client, loader, repository, image_downloader, images_dir
            )
            await collector.collect_single(artist_id)
            images = await collector.download_images()
            count = await collector.load()
            return f"Исполнитель {artist_id}: в БД {count}, аватаров {images}"


async def _run_albums_parse(
    mode: str,
    page: int,
    per_page: int,
    genre: str | None,
    album_id: int | None,
) -> str:
    timeout = aiohttp.ClientTimeout(TIMEOUT)
    semaphore = asyncio.Semaphore(N_CONCURRENT)

    async with (
        aiohttp.ClientSession(headers=API_HEADERS, timeout=timeout) as api_session,
        aiohttp.ClientSession(headers=CDN_HEADERS, timeout=timeout) as cdn_session,
        get_session() as db,
    ):
        artist_repo = ArtistRepository(db)
        album_repo = AlbumRepository(db)
        genre_repo = GenreRepository(db)
        song_repo = SongRepository(db)

        artist_ids_path = build_ids_data_path(Path(settings.base_dumps_folder), "artists")
        album_ids_path = build_ids_data_path(Path(settings.base_dumps_folder), "albums")

        image_downloader = ImageDownloader(cdn_session, semaphore)
        client = DiscogsClient(api_session, semaphore)
        covers_dir = Path(settings.album_covers_folder)
        avatars_dir = Path(settings.artist_avatars_folder)

        started = perf_counter()

        if mode == "list":
            path = build_list_data_path(
                Path(settings.base_dumps_folder),
                "albums", "list", page, per_page,
            )
        else:
            path = build_object_data_path(
                Path(settings.base_dumps_folder),
                "albums", "detail", album_id,
            )

        album_loader = AlbumLoader(path, album_ids_path)
        artist_loader = ArtistLoader(path, artist_ids_path)
        collector = AlbumCollector(
            db,
            album_repo, 
            artist_repo, 
            genre_repo, 
            song_repo,
            client, 
            image_downloader, 
            album_loader,
            artist_loader,
            covers_dir,
            avatars_dir,
            settings.default_artist_avatar_path,
            settings.default_album_cover_path
        )

        if mode == "list":
            await collector.collect(page=page, per_page=per_page, genre=genre)
        else:
            await collector.collect_single(album_id)

        covers = await collector.download_covers()
        avatars = await collector.download_avatars()
        albums_count, artists_count, genres_count, songs_count = await collector.load()
        elapsed = perf_counter() - started

        if mode == "list":
            return (
                f"Альбомы (стр. {page}, {per_page} эл., жанр {genre or '—'}): "
                f"в БД {albums_count} альбомов, {artists_count} исполнителей, "
                f"{genres_count} жанров, {songs_count} песен; "
                f"обложек {covers}, аватаров {avatars}; {elapsed:.2f} с"
            )
        return (
            f"Альбом {album_id}: "
            f"в БД {albums_count} альбомов, {artists_count} исполнителей, "
            f"{genres_count} жанров, {songs_count} песен; "
            f"обложек {covers}, аватаров {avatars}; {elapsed:.2f} с"
        )


@ui.page("/parse")
def parse_page() -> None:
    layout()
    ui.label("Парсинг данных").classes("text-h5 q-mb-md")

    per_page_values = _per_page_options()
    default_per_page = per_page_values[0] if per_page_values else 10

    with ui.card().classes("w-full q-pa-md"):
        domain = ui.select(
            label="Домен",
            options={"artists": "Artists", "albums": "Albums"},
            value="artists",
        ).classes("w-64")

        mode = ui.toggle(
            {"list": "Список", "single": "Один объект"}, value="list"
        ).props("spread").classes("q-mt-md")

        with ui.row().classes("items-end gap-4 q-mt-md") as list_row:
            page_inp = ui.number(
                "Страница", value=1, min=1, step=1, precision=0
            ).classes("w-32")
            per_page_select = ui.select(
                label="На страницу",
                options=per_page_values,
                value=default_per_page,
            ).classes("w-32")

        with ui.row().classes("items-end gap-4 q-mt-md") as genre_row:
            genre_select = ui.select(
                label="Жанр",
                options=[g.value for g in Genres],
                value=None,
                clearable=True,
            ).classes("w-64")

        with ui.row().classes("items-end gap-4 q-mt-md") as artist_single_row:
            artist_id_inp = ui.number(
                "ID исполнителя", min=1, step=1, precision=0
            ).classes("w-48")

        with ui.row().classes("items-end gap-4 q-mt-md") as album_single_row:
            album_id_inp = ui.number(
                "ID альбома", min=1, step=1, precision=0
            ).classes("w-48")

        def update_visibility() -> None:
            is_list = mode.value == "list"
            is_albums = domain.value == "albums"
            list_row.set_visibility(is_list)
            genre_row.set_visibility(is_list and is_albums)
            artist_single_row.set_visibility(not is_list and not is_albums)
            album_single_row.set_visibility(not is_list and is_albums)

        mode.on_value_change(update_visibility)
        domain.on_value_change(update_visibility)
        update_visibility()

        status = ui.label("").classes("text-body2 q-mt-md")
        spinner = ui.spinner(size="md").classes("q-mt-sm")
        spinner.set_visibility(False)

        async def on_run() -> None:
            page_val = int(page_inp.value) if page_inp.value else 1
            per_page_val = int(per_page_select.value) if per_page_select.value else default_per_page

            # Валидация
            if mode.value == "list" and domain.value == "albums" and not genre_select.value:
                ui.notify("Выберите жанр для списка альбомов", type="warning")
                return
            if mode.value == "single":
                if domain.value == "artists" and not artist_id_inp.value:
                    ui.notify("Введите ID исполнителя", type="warning")
                    return
                if domain.value == "albums" and not album_id_inp.value:
                    ui.notify("Введите ID альбома", type="warning")
                    return

            button.disable()
            status.text = "Выполняется..."
            spinner.set_visibility(True)
            try:
                if domain.value == "artists":
                    result = await _run_artists_parse(
                        mode=mode.value,
                        page=page_val,
                        per_page=per_page_val,
                        artist_id=(
                            int(artist_id_inp.value)
                            if mode.value == "single" and artist_id_inp.value
                            else None
                        ),
                    )
                else:
                    result = await _run_albums_parse(
                        mode=mode.value,
                        page=page_val,
                        per_page=per_page_val,
                        genre=(
                            genre_select.value
                            if mode.value == "list"
                            else None
                        ),
                        album_id=(
                            int(album_id_inp.value)
                            if mode.value == "single" and album_id_inp.value
                            else None
                        ),
                    )
                status.text = result
                ui.notify("Парсинг завершён", type="positive")
            except Exception as exc:
                logger.exception("parse failed")
                status.text = f"Ошибка: {exc}"
                ui.notify(f"Ошибка: {exc}", type="negative")
            finally:
                button.enable()
                spinner.set_visibility(False)

        button = ui.button("Запустить", on_click=on_run).props("color=primary").classes("q-mt-md")


def layout() -> ui.left_drawer:
    with ui.left_drawer(value=False, bordered=True) as drawer:
        with ui.list().props('nav'):
            ui.item_label('Разделы').classes('text-subtitle2 text-grey-7 q-pa-sm')

            with ui.item(on_click=lambda: ui.navigate.to('/albums')).props('clickable'):
                with ui.item_section().props('avatar'):
                    ui.icon('album')
                with ui.item_section():
                    ui.item_label('Альбомы')

            with ui.item(on_click=lambda: ui.navigate.to('/artists')).props('clickable'):
                with ui.item_section().props('avatar'):
                    ui.icon('person')
                with ui.item_section():
                    ui.item_label('Исполнители')

            with ui.item(on_click=lambda: ui.navigate.to('/parse')).props('clickable'):
                with ui.item_section().props('avatar'):
                    ui.icon('play_arrow')
                with ui.item_section():
                    ui.item_label('Парсинг')

    with ui.header().classes('items-center q-px-md'):
        ui.button(icon='menu', on_click=drawer.toggle).props('flat color=white round')
        ui.label('Music Parser').classes('text-h6 q-ml-sm')

    return drawer


def collect_pages_info(dump_dir: Path) -> dict[int, int]:
    pages: dict[int, int] = defaultdict(int)

    for file_path in sorted(dump_dir.iterdir()):
        if not file_path.is_file() or file_path.suffix not in {".json", ".jsonl"}:
            continue

        stem = file_path.stem
        try:
            page_part, per_page_part = stem.split("&")
            page = int(page_part.split("=")[1])
            per_page = int(per_page_part.split("=")[1])
        except (ValueError, IndexError):
            logger.warning("Unexpected dump filename: %s", file_path.name)
            continue

        pages[page] = max(pages[page], per_page)

    return dict(pages)


def load_albums_from_dumps() -> list[AlbumDTO]:
    dump_dir = Path(settings.base_dumps_folder) / "albums"
    if not dump_dir.exists():
        logger.warning("Dumps folder not found: %s", dump_dir)
        return []

    unique: dict[str, AlbumDTO] = {}
    
    total = 0

    for file_path in sorted(dump_dir.rglob("*")):
        if not file_path.is_file() or file_path.suffix not in {".json", ".jsonl"} or file_path.stem == "ids":
            continue

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                raw = f.read()

                if not raw.strip():
                    continue

                items = json.loads(raw)

                albums = [AlbumDTO.from_dict(data) for data in items]

                total += len(albums)
                for album in albums:
                    if album.name not in unique:
                        unique[album.name] = album
        except (OSError, UnicodeDecodeError) as e:
            logger.warning("Failed to read %s: %s", file_path, e)

    if total != len(unique):
        logger.info("Loaded %s albums, %s duplicates skipped", len(unique), total - len(unique))

    return list(unique.values())


def load_artists_from_dumps() -> list[ArtistDTO]:
    dump_dir = Path(settings.base_dumps_folder) / "artists"
    if not dump_dir.exists():
        logger.warning("Dumps folder not found: %s", dump_dir)
        return []

    unique: dict[str, ArtistDTO] = {}
    
    total = 0

    for file_path in sorted(dump_dir.rglob("*")):
        logger.info("file_path %s", file_path)
        if not file_path.is_file() or file_path.suffix not in {".json", ".jsonl"} or file_path.stem == "ids":
            continue

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        artist = ArtistDTO.from_dict(json.loads(line))
                    except (KeyError, ValueError) as e:
                        logger.warning("Bad line in %s: %s", file_path, e)
                        continue

                    total += 1
                    if artist.username not in unique:
                        unique[artist.username] = artist
        except (OSError, UnicodeDecodeError) as e:
            logger.warning("Failed to read %s: %s", file_path, e)

    if total != len(unique):
        logger.info("Loaded %s artists, %s duplicates skipped", len(unique), total - len(unique))

    return list(unique.values())


def _avatar_url(avatar_path: str) -> str:
    if not avatar_path:
        return ""
    p = Path(avatar_path)
    try:
        p.relative_to(_avatars_dir)
        return f"/avatars/{p.name}"
    except ValueError:
        return ""


def _cover_url(cover_path: str) -> str:
    if not cover_path:
        return ""
    p = Path(cover_path)
    try:
        p.relative_to(_covers_dir)
        return f"/covers/{p.name}"
    except ValueError:
        return ""

    
def _per_page_options() -> list[int]:
    if hasattr(PER_PAGES, "__members__"):        
        return [int(m.value) for m in PER_PAGES]
    return [int(p) for p in PER_PAGES]


@ui.page("/")
def index_page() -> None:
    layout()


@ui.page("/albums")
def albums_page() -> None:
    layout()
    ui.label("Альбомы").classes("text-h5 q-mb-md")

    dump_dir = Path(settings.base_dumps_folder) / "albums" / "list"
    pages_info = collect_pages_info(dump_dir) if dump_dir.exists() else {}

    with ui.card().classes("w-full q-mb-md q-pa-md"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("info").classes("text-grey-7")
            ui.label("Собранные страницы").classes("text-subtitle2")
        if pages_info:
            with ui.row().classes("gap-2 q-mt-sm"):
                for page in sorted(pages_info):
                    ui.badge(
                        f"стр. {page} — {pages_info[page]} эл."
                    ).props("color=primary outline")
        else:
            ui.label("Данных пока нет").classes("text-body2 text-grey-7 q-mt-sm")

    albums = load_albums_from_dumps()
    all_rows = [
        {
            "name": a.name,
            "cover": _cover_url(a.cover),
            "publication_date": (
                a.publication_date.date().isoformat()
                if a.publication_date
                else ""
            ),
        }
        for a in albums
    ]

    columns = [
        {"name": "cover", "label": "Обложка", "field": "cover", "align": "left"},
        {"name": "name", "label": "Название", "field": "name", "align": "left", "sortable": True},
        {"name": "publication_date", "label": "Дата публикации", "field": "publication_date", "align": "left", "sortable": True},
    ]

    with ui.row().classes("w-full items-center q-mb-md"):
        filter_input = ui.input(
            label="Фильтр по названию",
            placeholder="Введите название...",
        ).classes("w-64")

    table = ui.table(columns=columns, rows=all_rows, row_key="name").classes("w-full")

    table.add_slot(
        "body-cell-cover",
        """
        <q-td :props="props">
            <q-img
                v-if="props.value"
                :src="props.value"
                style="width: 60px; height: 60px; border-radius: 4px; object-fit: cover;">
            </q-img>
            <q-icon v-else name="album" size="60px" />
        </q-td>
        """,
    )

    def on_filter_change(e) -> None:
        query = (e.value or "").strip().lower()
        table.rows = (
            [r for r in all_rows if query in r["name"].lower()]
            if query
            else all_rows
        )
        table.update()

    filter_input.on_value_change(on_filter_change)


@ui.page("/artists")
def artists_page() -> None:
    layout()
    ui.label("Исполнители").classes("text-h5 q-mb-md")

    dump_dir = Path(settings.base_dumps_folder) / "artists" / "list"
    pages_info = collect_pages_info(dump_dir) if dump_dir.exists() else {}

    with ui.card().classes("w-full q-mb-md q-pa-md"):
        with ui.row().classes("items-center gap-2"):
            ui.icon("info").classes("text-grey-7")
            ui.label("Собранные страницы").classes("text-subtitle2")
        if pages_info:
            with ui.row().classes("gap-2 q-mt-sm"):
                for page in sorted(pages_info):
                    ui.badge(
                        f"стр. {page} — {pages_info[page]} эл."
                    ).props("color=primary outline")
        else:
            ui.label("Данных пока нет").classes("text-body2 text-grey-7 q-mt-sm")

    artists = load_artists_from_dumps()
    all_rows = [
        {
            "username": a.username,
            "avatar": _avatar_url(a.avatar),
            "description": (a.description[:100] or "").strip(),
        }
        for a in artists
    ]

    columns = [
        {"name": "avatar", "label": "Аватар", "field": "avatar", "align": "left"},
        {"name": "username", "label": "Имя", "field": "username", "align": "left", "sortable": True},
        {"name": "description", "label": "Описание", "field": "description", "align": "left"},
    ]

    with ui.row().classes("w-full items-center q-mb-md"):
        filter_input = ui.input(
            label="Фильтр по username",
            placeholder="Введите имя...",
        ).classes("w-64")

    table = ui.table(columns=columns, rows=all_rows, row_key="username").classes("w-full")

    table.add_slot(
        "body-cell-avatar",
        """
        <q-td :props="props">
            <q-img
                v-if="props.value"
                :src="props.value"
                style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover;">
            </q-img>
            <q-icon v-else name="person" size="40px" />
        </q-td>
        """,
    )

    def on_filter_change(e) -> None:
        query = (e.value or "").strip().lower()
        table.rows = [r for r in all_rows if query in r["username"].lower()] if query else all_rows
        table.update()

    filter_input.on_value_change(on_filter_change)


if __name__ in {"__main__", "__mp_main__"}:
    setup_logging()
    ui.run(title="Music Parser")
