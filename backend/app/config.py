
import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict

# Determine absolute path to project directories
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))
ENV_PATH_ROOT = os.path.join(PROJECT_ROOT, ".env")
ENV_PATH_LOCAL = os.path.join(BACKEND_DIR, ".env")


class Settings(BaseSettings):
    APP_NAME: str = "KuralAI"
    VERSION: str = "1.0.0"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    CORS_ORIGINS: str = (
        "http://localhost:5173,http://localhost:3000,"
        "http://127.0.0.1:5173,http://localhost:80"
    )

    # AI Provider
    AI_PROVIDER: str = "auto"

    # Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3-flash-preview"
    GEMINI_FALLBACK_MODEL: str = "gemini-3.1-flash-lite"

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    # Authentication
    JWT_SECRET_KEY: str = ""

    # Database
    DATABASE_PATH: str = "kuralai.db"
    DATABASE_URL: str = ""

    model_config = SettingsConfigDict(
        env_file=[ENV_PATH_ROOT, ENV_PATH_LOCAL, ".env"],
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def use_postgres(self) -> bool:
        return bool(self.DATABASE_URL.strip())

    @property
    def cors_origin_list(self) -> List[str]:
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    @property
    def resolved_provider(self) -> str:
        requested = (self.AI_PROVIDER or "auto").strip().lower()

        if requested == "demo":
            return "demo"
        if requested == "gemini":
            return "gemini"
        if requested == "openai":
            return "openai"

        if self.GEMINI_API_KEY.strip():
            return "gemini"
        if self.OPENAI_API_KEY.strip():
            return "openai"

        return "demo"

    @property
    def is_demo_mode(self) -> bool:
        return self.resolved_provider == "demo"


settings = Settings()
