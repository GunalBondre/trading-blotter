"""Settings, read from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings

_REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    database_url: str = "postgresql://blotter:blotter@localhost:5433/blotter"
    db_pool_min: int = Field(default=2, ge=0)
    db_pool_max: int = Field(default=10, ge=1)
    db_command_timeout_s: float = Field(default=5.0, gt=0)

    log_level: str = "INFO"

    # Outbound messages buffered per WebSocket client before it counts as slow.
    ws_client_queue_size: int = Field(default=1000, ge=1)

    migrations_dir: Path = _REPO_ROOT / "db" / "migrations"
    seeds_dir: Path = _REPO_ROOT / "db" / "seeds"


@lru_cache
def get_settings() -> Settings:
    return Settings()
