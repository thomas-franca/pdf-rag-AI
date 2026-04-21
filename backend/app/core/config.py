from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "PDF RAG Assistant"
    app_env: str = "development"
    database_url: str = f"sqlite:///{(BASE_DIR / 'app.db').as_posix()}"
    uploads_dir: Path = BASE_DIR / "uploads"
    frontend_api_url: str = "http://127.0.0.1:8000"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2"
    ollama_timeout_seconds: int = 120
    ollama_max_context_chars: int = 12000
    chunk_size: int = 800
    chunk_overlap: int = 120
    retrieval_limit: int = 4

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    return settings
