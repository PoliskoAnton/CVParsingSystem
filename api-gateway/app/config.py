import os
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    database_url: str
    redis_url: str

    class Config:
        env_file = Path(__file__).parent / ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()