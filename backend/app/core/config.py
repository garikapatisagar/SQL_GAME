from functools import lru_cache
from typing import List

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = "Shadow Query: The Data Conspiracy"

    db_host: str = Field(default="db", env="POSTGRES_HOST")
    db_port: int = Field(default=5432, env="POSTGRES_PORT")
    db_name: str = Field(default="shadow_query", env="POSTGRES_DB")
    db_user: str = Field(default="game_reader", env="GAME_DB_USER")
    db_password: str = Field(default="readonlypass", env="GAME_DB_PASSWORD")
    db_min_conn: int = Field(default=1, env="DB_MIN_CONN")
    db_max_conn: int = Field(default=5, env="DB_MAX_CONN")

    query_row_limit: int = Field(default=100, env="QUERY_ROW_LIMIT")
    query_timeout_ms: int = Field(default=8000, env="QUERY_TIMEOUT_MS")

    allowed_origins: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ],
        env="ALLOWED_ORIGINS",
    )

    class Config:
        case_sensitive = False
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def database_dsn(self) -> str:
        return (
            f"dbname={self.db_name} user={self.db_user} "
            f"password={self.db_password} host={self.db_host} port={self.db_port}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()

