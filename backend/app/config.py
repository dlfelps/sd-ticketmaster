from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://ticketmaster:ticketmaster@localhost:5432/ticketmaster"
    redis_url: str = "redis://localhost:6379"
    jwt_secret: str = "your-secret-key-change-in-production"
    jwt_expiry_hours: int = 24
    reservation_ttl_seconds: int = 600  # 10 minutes

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
