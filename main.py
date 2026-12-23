import json
import logging
import aiohttp
import asyncio
from pathlib import Path
from collections import defaultdict

from nicegui import app, ui

from core.settings import settings
from core.setup_logging import setup_logging
from core.config import N_CONCURRENT, TIMEOUT, API_HEADERS, CDN_HEADERS
from db.session import get_session
from collectors.artist import ArtistCollector
from repositories.artist import ArtistRepository
from clients.discogs import DiscogsClient
from clients.image_downloader import ImageDownloader
from loaders.artist import ArtistLoader
from utils.paths import build_list_data_path, build_object_data_path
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


ALBUMS = [
    {'title': 'The Dark Side of the Moon', 'artist': 'Pink Floyd', 'year': 1973, 'genre': 'Progressive Rock'},
    {'title': 'Abbey Road', 'artist': 'The Beatles', 'year': 1969, 'genre': 'Rock'},
    {'title': 'Thriller', 'artist': 'Michael Jackson', 'year': 1982, 'genre': 'Pop'},
    {'title': 'Nevermind', 'artist': 'Nirvana', 'year': 1991, 'genre': 'Grunge'},
    {'title': 'Random Access Memories', 'artist': 'Daft Punk', 'year': 2013, 'genre': 'Electronic'},
]

ARTISTS = [
    {'name': 'The Beatles', 'country': 'United Kingdom', 'active': '1960–1970', 'genre': 'Rock'},
    {'name': 'Pink Floyd', 'country': 'United Kingdom', 'active': '1965–1995', 'genre': 'Progressive Rock'},
    {'name': 'Nirvana', 'country': 'United States', 'active': '1987–1994', 'genre': 'Grunge'},
    {'name': 'Daft Punk', 'country': 'France', 'active': '1993–2021', 'genre': 'Electronic'},
    {'name': 'Miles Davis', 'country': 'United States', 'active': '1944–1991', 'genre': 'Jazz'},
]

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

        if mode == "list":
            path = build_list_data_path(
                Path(settings.base_dumps_folder), "artists", "list", page, per_page
            )
            loader = ArtistLoader(path)
            collector = ArtistCollector(
                client, loader, repository, image_downloader, images_dir
            )
            await collector.collect(page=page, per_page=per_page)
            images = await collector.download_images()
            count = await collector.load()
            return f"Список (стр. {page}, {per_page} эл.): в БД {count}, аватаров {images}"
        else:
            detail_path = build_object_data_path(Path(settings.base_dumps_folder), "artists", "detail", "artist_id", artist_id)
            loader = ArtistLoader(detail_path)
            collector = ArtistCollector(
                client, loader, repository, image_downloader, images_dir
            )
            await collector.collect_single(artist_id)
            images = await collector.download_images()
            count = await collector.load()
            return f"Исполнитель {artist_id}: в БД {count}, аватаров {images}"


@ui.page("/parse")
def parse_page() -> None:
    layout()
    ui.label("Парсинг данных").classes("text-h5 q-mb-md")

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
            per_page_inp = ui.number(
                "На страницу", value=10, min=1, max=100, step=1, precision=0
            ).classes("w-32")

        with ui.row().classes("items-end gap-4 q-mt-md") as single_row:
            artist_id_inp = ui.number(
                "ID исполнителя", min=1, step=1, precision=0
            ).classes("w-48")

        def update_visibility() -> None:
            is_list = mode.value == "list"
            list_row.set_visibility(is_list)
            single_row.set_visibility(not is_list)

        mode.on_value_change(update_visibility)
        update_visibility()

        status = ui.label("").classes("text-body2 q-mt-md")
        spinner = ui.spinner(size="md").classes("q-mt-sm")
        spinner.set_visibility(False)

        async def on_run() -> None:
            if domain.value != "artists":
                ui.notify("Пока поддерживаются только исполнители", type="warning")
                return
            if mode.value == "single" and not artist_id_inp.value:
                ui.notify("Введите ID исполнителя", type="warning")
                return

            button.disable()
            status.text = "Выполняется..."
            spinner.set_visibility(True)
            try:
                result = await _run_artists_parse(
                    mode=mode.value,
                    page=int(page_inp.value),
                    per_page=int(per_page_inp.value),
                    artist_id=int(artist_id_inp.value) if artist_id_inp.value else None,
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
    dump_dir = Path(settings.base_dumps_folder) / "albums" / "list"
    if not dump_dir.exists():
        logger.warning("Dumps folder not found: %s", dump_dir)
        return []

    unique: dict[str, AlbumDTO] = {}
    
    total = 0

    for file_path in sorted(dump_dir.iterdir()):
        if not file_path.is_file() or file_path.suffix not in {".json", ".jsonl"}:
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
    dump_dir = Path(settings.base_dumps_folder) / "artists" / "list"
    if not dump_dir.exists():
        logger.warning("Dumps folder not found: %s", dump_dir)
        return []

    unique: dict[str, ArtistDTO] = {}
    
    total = 0

    for file_path in sorted(dump_dir.iterdir()):
        if not file_path.is_file() or file_path.suffix not in {".json", ".jsonl"}:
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
    """Превращает локальный путь из DTO в URL вида /avatars/<file>.
    Если путь не внутри папки аватаров — возвращает пустую строку."""
    if not avatar_path:
        return ""
    p = Path(avatar_path)
    try:
        p.relative_to(_avatars_dir)
        return f"/avatars/{p.name}"
    except ValueError:
        return ""


def _cover_url(cover_path: str) -> str:
    """Превращает локальный путь обложки в URL /covers/<file>.
    Если путь не внутри папки обложек — возвращает '' (сработает fallback-иконка)."""
    if not cover_path:
        return ""
    p = Path(cover_path)
    try:
        p.relative_to(_covers_dir)
        return f"/covers/{p.name}"
    except ValueError:
        return ""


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
