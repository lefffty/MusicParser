from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="APP_",
        extra="ignore",
    )

    db_driver: str
    db_name: str
    db_user: str
    db_password: str
    db_host: str
    db_port: int
    test_db_name: str
    discogs_token: str
    artist_avatars_folder: str
    album_covers_folder: str
    default_artist_avatar_path: str
    default_album_cover_path: str
    base_dumps_folder: str

    @property
    def db_uri(self):
        return "{}://{}:{}@{}:{}/{}".format(
            self.db_driver,
            self.db_user,   
            self.db_password,
            self.db_host,
            self.db_port,
            self.db_name
        )

    @property
    def test_db_uri(self):
        return "{}://{}:{}@{}:{}/{}".format(
            self.db_driver,
            self.db_user,   
            self.db_password,
            self.db_host,
            self.db_port,
            self.test_db_name
        )


settings = Settings()
