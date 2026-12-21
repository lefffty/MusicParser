from sqlalchemy import (BigInteger, Identity, Index, PrimaryKeyConstraint,
                        String, UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .artist import ArtistArtistgenre
from .base import Base


class GenreGenre(Base):
    __tablename__ = 'genre_genre'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='genre_genre_pkey'),
        UniqueConstraint('name', name='genre_genre_name_key'),
        Index('genre_genre_name_4deccffc_like', 'name', postgresql_ops={'name': 'varchar_pattern_ops'})
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(32), nullable=False)
    description: Mapped[str] = mapped_column(String(512), nullable=False)

    artist_artistgenre: Mapped[list['ArtistArtistgenre']] = relationship('ArtistArtistgenre', back_populates='genre')
    albums_albumgenre: Mapped[list['AlbumsAlbumgenre']] = relationship('AlbumsAlbumgenre', back_populates="genre")
