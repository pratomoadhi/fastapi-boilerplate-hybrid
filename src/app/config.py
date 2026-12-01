from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", extra="ignore")

    app_name: str = "Hybrid Boilerplate API"
    env: str = "dev"
    database_url: str = "sqlite+aiosqlite:///./data/app.db"
    sqlite_busy_timeout_ms: int = 5000

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    def ensure_sqlite_dir(self) -> None:
        if not self.is_sqlite or ":memory:" in self.database_url:
            return
        raw_path = self.database_url.split("///", maxsplit=1)[-1].split("?", maxsplit=1)[0]
        if raw_path:
            Path(raw_path).parent.mkdir(parents=True, exist_ok=True)


settings = Settings()