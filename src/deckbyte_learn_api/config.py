from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    debug: bool = False

    jwt_secret: str
    jwt_expire_minutes: int = 60 * 24 * 7

    db_user: str
    db_password: str
    db_name: str
    db_host: str = "localhost"
    db_port: int = 5432

    google_client_id: str

    cors_allowed_origins: str = ""

    admin_username: str
    admin_password: str
    admin_session_secret: str

    # --- Cloudflare R2 (media) ---
    r2_endpoint: str
    r2_access_key_id: str
    r2_secret_access_key: str
    r2_bucket_name: str
    media_domain: str
    max_image_upload_mb: int = 5

    bunny_library_id: str = ""
    bunny_token_key: str = ""
    bunny_token_ttl_seconds: int = 300

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.cors_allowed_origins.split(",") if o.strip()]


settings = Settings()  # type:ignore
