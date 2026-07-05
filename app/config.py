"""Application configuration loaded from environment / .env file."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- general ---
    APP_ENV: str = "local"
    DATABASE_URL: str = "sqlite:///./ai_ops.db"

    # --- Alem Plus / Gemma4 (OpenAI-compatible) ---
    ALEMPLUS_API_KEY: str = ""
    ALEMPLUS_BASE_URL: str = "https://llm.alem.ai/v1"
    ALEMPLUS_MODEL: str = "gemma4"

    # --- LLM behaviour ---
    LLM_ENABLED: bool = False
    LLM_TIMEOUT_SECONDS: int = 30

    # --- Extension toggles (students enable these) ---
    # TODO(student): set to True once you implement the Redis cache extension.
    REDIS_CACHE_ENABLED: bool = False
    REDIS_URL: str = "redis://localhost:6379/0"

    # TODO(student): set to True once you implement the Langfuse extension.
    LANGFUSE_ENABLED: bool = False
    LANGFUSE_PUBLIC_KEY: str = ""
    LANGFUSE_SECRET_KEY: str = ""
    LANGFUSE_HOST: str = "https://cloud.langfuse.com"


settings = Settings()
