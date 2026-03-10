import os
from functools import lru_cache


class Settings:
    PROJECT_NAME: str = "Car Listings Backend"
    BACKEND_CORS_ORIGINS: list[str] = [
        os.getenv("FRONTEND_ORIGIN", "http://localhost:5173"),
    ]

    SQLALCHEMY_DATABASE_URI: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:postgres@db:5432/cars",
    )

    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "CHANGE_ME")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

    SCRAPER_INTERVAL_SECONDS: int = int(os.getenv("SCRAPER_INTERVAL_SECONDS", "600"))


@lru_cache
def get_settings() -> Settings:
    return Settings()

