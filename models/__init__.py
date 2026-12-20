from .base import Base
from .album import (
    AlbumsAlbum,
    AlbumsAlbumsong,
    AlbumsAlbumgenre,
    AlbumsAlbumartist
)
from .artist import (
    ArtistArtist,
    ArtistArtistgenre,
    ArtistRelatedartists,
)
from .genre import (
    GenreGenre
)
from .song import (
    SongSong
)

__all__ = [
    "Base",
    "AlbumsAlbum",
    "AlbumsAlbumsong",
    "AlbumsAlbumgenre",
    "AlbumsAlbumartist",
    "ArtistArtist",
    "ArtistArtistgenre",
    "ArtistRelatedartists",
    "GenreGenre",
    "SongSong",
]
