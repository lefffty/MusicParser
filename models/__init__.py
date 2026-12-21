from .album import (AlbumsAlbum, AlbumsAlbumartist, AlbumsAlbumgenre,
                    AlbumsAlbumsong)
from .artist import ArtistArtist, ArtistArtistgenre, ArtistRelatedartists
from .base import Base
from .genre import GenreGenre
from .song import SongSong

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
