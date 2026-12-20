import datetime

from sqlalchemy import BigInteger, Identity, PrimaryKeyConstraint, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class SongSong(Base):
    __tablename__ = 'song_song'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='song_song_pkey'),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    duration: Mapped[datetime.time] = mapped_column(Time, nullable=False)

    albums_albumsong = relationship("AlbumsAlbumsong", back_populates="song")
