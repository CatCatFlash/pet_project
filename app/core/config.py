from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "Pet AI Companion Backend"
    APP_VERSION: str = "0.1.0"
    APP_DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    MYSQL_HOST: str = "127.0.0.1"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "root"
    MYSQL_DB: str = "pet_ai"
    MYSQL_CHARSET: str = "utf8mb4"

    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    REDIS_CODE_EXPIRE_SECONDS: int = 300

    MEDIA_ROOT: str = "storage/media"
    MEDIA_URL_PREFIX: str = "/media"

    JWT_SECRET_KEY: str = Field(default="change-me", min_length=8)
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60
    AI_CHAT_ENABLE_REAL_PROVIDER: bool = True
    AI_CHAT_API_KEY: str = ""
    AI_CHAT_BASE_URL: str = "https://api.deepseek.com"
    AI_CHAT_MODEL: str = "deepseek-chat"
    AI_CHAT_TIMEOUT: float = 15.0

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        case_sensitive=True,
    )

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return (
            "mysql+pymysql://"
            f"{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
            f"?charset={self.MYSQL_CHARSET}"
        )

    @property
    def REDIS_URL(self) -> str:
        if self.REDIS_PASSWORD:
            return (
                "redis://:"
                f"{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
            )
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"


settings = Settings()
