"""
Application configuration settings loaded from environment variables.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # Database
    DATABASE_URL: str

    # AI Providers
    OPENAI_API_KEY: str
    ANTHROPIC_API_KEY: str | None = None

    # Web Research (optional)
    TAVILY_API_KEY: str | None = None

    # Cloudflare R2
    R2_ACCESS_KEY_ID: str | None = None
    R2_SECRET_ACCESS_KEY: str | None = None
    R2_BUCKET_NAME: str = "edai-content"
    R2_ACCOUNT_ID: str | None = None
    R2_ENDPOINT_URL: str | None = None

    # Security
    JWT_SECRET: str
    NEXTAUTH_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    DISABLE_AUTH: bool = False  # Set to True to bypass authentication for testing

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    GENERATION_LIMIT_PER_HOUR: int = 10

    # Storage Limits
    STORAGE_QUOTA_BYTES: int = 524288000  # 500MB
    STORAGE_WARNING_THRESHOLD: float = 0.8  # 80%

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse comma-separated origins into list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


# Global settings instance
settings = Settings()
