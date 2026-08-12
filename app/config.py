from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: str
    openai_api_key: str
    openai_model: str = "gpt-4.1-mini"
    database_url: str = "sqlite+aiosqlite:///./data/lexpilot.db"
    max_context_chunks: int = 6
    max_file_mb: int = 15

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
