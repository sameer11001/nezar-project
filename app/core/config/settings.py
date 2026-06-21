from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional

class Settings(BaseSettings):
    postgres_database_url: str = "postgresql+asyncpg://darAljamal:secret@postgres:5432/darAljamal"
    db_echo: bool = False
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_timeout: int = 30
    db_pool_recycle: int = 1800

    minio_endpoint: str = "http://minio:9000"
    minio_access_key: str = "admin"
    minio_secret_key: str = "password"
    minio_use_ssl: bool = False
    minio_region: str = "us-east-1"
    minio_bucket_name: str = "dar-aljamal"
    minio_make_public: bool = True

    ADMIN_PASSWORD_HASH: str = "$2b$12$Npx2yA07P9jE4U4N1F1.vOHyV.A4j6v6C8eLg6fB4G7zM9yWJ2QMW"
    JWT_SECRET_KEY: str = "super-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60
    
    ALLOWED_MIME_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp", "image/svg+xml"]
    MAX_UPLOAD_SIZE_MB: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        env_parse_none_str="string",
    )

settings = Settings()
