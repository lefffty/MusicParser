from typing import Optional

from sqlalchemy import (BigInteger, ForeignKeyConstraint, Identity, Index,
                        PrimaryKeyConstraint, String, Text, UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class ArtistArtist(Base):
    __tablename__ = 'artist_artist'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='artist_artist_pkey'),
        UniqueConstraint('username', name='artist_artist_username_key'),
        Index('artist_artist_username_c6e2c896_like', 'username', postgresql_ops={'username': 'varchar_pattern_ops'})
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), nullable=False)
    avatar: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    artist_artistgenre: Mapped[list['ArtistArtistgenre']] = relationship('ArtistArtistgenre', back_populates='artist')
    artist_relatedartists_artist: Mapped[list['ArtistRelatedartists']] = relationship('ArtistRelatedartists', foreign_keys='[ArtistRelatedartists.artist_id]', back_populates='artist')
    artist_relatedartists_related_artist: Mapped[list['ArtistRelatedartists']] = relationship('ArtistRelatedartists', foreign_keys='[ArtistRelatedartists.related_artist_id]', back_populates='related_artist')
    albums_albumartist: Mapped[list['AlbumsAlbumartist']] = relationship('AlbumsAlbumartist', back_populates="artist")


class ArtistArtistgenre(Base):
    __tablename__ = 'artist_artistgenre'
    __table_args__ = (
        ForeignKeyConstraint(['artist_id'], ['artist_artist.id'], deferrable=True, initially='DEFERRED', name='artist_artistgenre_artist_id_501f2515_fk_artist_artist_id'),
        ForeignKeyConstraint(['genre_id'], ['genre_genre.id'], deferrable=True, initially='DEFERRED', name='artist_artistgenre_genre_id_89e974b0_fk_genre_genre_id'),
        PrimaryKeyConstraint('id', name='artist_artistgenre_pkey'),
        Index('artist_artistgenre_artist_id_501f2515', 'artist_id'),
        Index('artist_artistgenre_genre_id_89e974b0', 'genre_id')
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    artist_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    genre_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    artist: Mapped['ArtistArtist'] = relationship('ArtistArtist', back_populates='artist_artistgenre')
    genre: Mapped['GenreGenre'] = relationship('GenreGenre', back_populates='artist_artistgenre')


class ArtistRelatedartists(Base):
    __tablename__ = 'artist_relatedartists'
    __table_args__ = (
        ForeignKeyConstraint(['artist_id'], ['artist_artist.id'], deferrable=True, initially='DEFERRED', name='artist_relatedartists_artist_id_284fb8de_fk_artist_artist_id'),
        ForeignKeyConstraint(['related_artist_id'], ['artist_artist.id'], deferrable=True, initially='DEFERRED', name='artist_relatedartist_related_artist_id_e759c537_fk_artist_ar'),
        PrimaryKeyConstraint('id', name='artist_relatedartists_pkey'),
        Index('artist_relatedartists_artist_id_284fb8de', 'artist_id'),
        Index('artist_relatedartists_related_artist_id_e759c537', 'related_artist_id')
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    artist_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    related_artist_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    artist: Mapped['ArtistArtist'] = relationship('ArtistArtist', foreign_keys=[artist_id], back_populates='artist_relatedartists_artist')
    related_artist: Mapped['ArtistArtist'] = relationship('ArtistArtist', foreign_keys=[related_artist_id], back_populates='artist_relatedartists_related_artist')
