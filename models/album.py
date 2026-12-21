import datetime
from typing import Optional

from sqlalchemy import (BigInteger, Date, ForeignKeyConstraint, Identity,
                        Index, PrimaryKeyConstraint, String)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .artist import ArtistArtist
from .base import Base
from .genre import GenreGenre
from .song import SongSong


class AlbumsAlbum(Base):
    __tablename__ = 'albums_album'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='albums_album_pkey'),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    cover: Mapped[str] = mapped_column(String(100), nullable=False)
    publication_date: Mapped[Optional[datetime.date]] = mapped_column(Date)

    albums_albumartist: Mapped[list['AlbumsAlbumartist']] = relationship('AlbumsAlbumartist', back_populates='album')
    albums_albumgenre: Mapped[list['AlbumsAlbumgenre']] = relationship('AlbumsAlbumgenre', back_populates='album')
    albums_albumsong: Mapped[list['AlbumsAlbumsong']] = relationship('AlbumsAlbumsong', back_populates='album')


class AlbumsAlbumartist(Base):
    __tablename__ = 'albums_albumartist'
    __table_args__ = (
        ForeignKeyConstraint(['album_id'], ['albums_album.id'], deferrable=True, initially='DEFERRED', name='albums_albumartist_album_id_fd54b89b_fk_albums_album_id'),
        ForeignKeyConstraint(['artist_id'], ['artist_artist.id'], deferrable=True, initially='DEFERRED', name='albums_albumartist_artist_id_5b3c27a8_fk_artist_artist_id'),
        PrimaryKeyConstraint('id', name='albums_albumartist_pkey'),
        Index('albums_albumartist_album_id_fd54b89b', 'album_id'),
        Index('albums_albumartist_artist_id_5b3c27a8', 'artist_id')
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    album_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    artist_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    album: Mapped['AlbumsAlbum'] = relationship('AlbumsAlbum', back_populates='albums_albumartist')
    artist: Mapped['ArtistArtist'] = relationship('ArtistArtist', back_populates='albums_albumartist')


class AlbumsAlbumgenre(Base):
    __tablename__ = 'albums_albumgenre'
    __table_args__ = (
        ForeignKeyConstraint(['album_id'], ['albums_album.id'], deferrable=True, initially='DEFERRED', name='albums_albumgenre_album_id_37965e7e_fk_albums_album_id'),
        ForeignKeyConstraint(['genre_id'], ['genre_genre.id'], deferrable=True, initially='DEFERRED', name='albums_albumgenre_genre_id_71fb5b40_fk_genre_genre_id'),
        PrimaryKeyConstraint('id', name='albums_albumgenre_pkey'),
        Index('albums_albumgenre_album_id_37965e7e', 'album_id'),
        Index('albums_albumgenre_genre_id_71fb5b40', 'genre_id')
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    album_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    genre_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    album: Mapped['AlbumsAlbum'] = relationship('AlbumsAlbum', back_populates='albums_albumgenre')
    genre: Mapped['GenreGenre'] = relationship('GenreGenre', back_populates='albums_albumgenre')


class AlbumsAlbumsong(Base):
    __tablename__ = 'albums_albumsong'
    __table_args__ = (
        ForeignKeyConstraint(['album_id'], ['albums_album.id'], deferrable=True, initially='DEFERRED', name='albums_albumsong_album_id_661f3b20_fk_albums_album_id'),
        ForeignKeyConstraint(['song_id'], ['song_song.id'], deferrable=True, initially='DEFERRED', name='albums_albumsong_song_id_f1bf27a0_fk_song_song_id'),
        PrimaryKeyConstraint('id', name='albums_albumsong_pkey'),
        Index('albums_albumsong_album_id_661f3b20', 'album_id'),
        Index('albums_albumsong_song_id_f1bf27a0', 'song_id')
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    album_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    song_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    album: Mapped['AlbumsAlbum'] = relationship('AlbumsAlbum', back_populates='albums_albumsong')
    song: Mapped['SongSong'] = relationship('SongSong', back_populates='albums_albumsong')
