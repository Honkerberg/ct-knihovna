from functools import lru_cache
from typing import List, Optional

from pydantic import AnyHttpUrl, validators
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Library Management System"
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "REST API for managing library book loans"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./library.db"

    # Security
    SECRET_KEY: str = "your-secret-key-here-change-in-production"

    # Development
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    ALLOWED_ORIGINS: List[AnyHttpUrl] = []

    # Logging
    LOG_LEVEL: str = "INFO"

    # Business Rules
    DEFAULT_LOAN_DAYS: int = 14
    MAX_LOANS_PER_USER: int = 5

    @validators("ALLOWED_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Optional[str]) -> List[str]:
        """Parse CORS origins from string or list"""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    @property
    def is_sqlite(self) -> bool:
        """Check if using SQLite database"""
        return "sqlite" in self.DATABASE_URL.lower()

    @property
    def is_postgresql(self) -> bool:
        """Check if using PostgreSQL database"""
        return "postgresql" in self.DATABASE_URL.lower()

    @property
    def database_type(self) -> str:
        """Get database type string"""
        if self.is_sqlite:
            return "sqlite"
        elif self.is_postgresql:
            return "postgresql"
        else:
            return "unknown"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get settings instance with caching.

    Uses lru_cache to ensure settings are created only once.
    Can be easily overridden in tests.

    Returns:
        Settings: Application settings instance
    """
    return Settings()


# For backward compatibility and convenience
settings = get_settings()
