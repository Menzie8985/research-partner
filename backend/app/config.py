from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# 先把 .env 里全部键写入 os.environ，便于 HTTP_PROXY / HTTPS_PROXY 等被 httpx 等库读取
_backend_dir = Path(__file__).resolve().parent.parent
load_dotenv(_backend_dir / ".env", override=False)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    semantic_scholar_api_key: str = ""

    jwt_secret: str = "dev-insecure-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 168

    database_url: str = "sqlite:///./data/app.db"
    upload_max_bytes: int = 15 * 1024 * 1024
    rate_limit_per_minute: int = 60
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173"

    allowed_upload_ext: frozenset[str] = frozenset(
        {".pdf", ".docx", ".txt", ".md", ".markdown", ".csv"}
    )


settings = Settings()
