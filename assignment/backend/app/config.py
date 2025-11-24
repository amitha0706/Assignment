from functools import lru_cache
from pydantic import BaseModel
from pydantic import Field
import os


class Settings(BaseModel):
    mongo_uri: str = Field(default_factory=lambda: os.getenv("MONGO_URI", "mongodb://mongodb:27017"))
    mongo_db_name: str = Field(default_factory=lambda: os.getenv("MONGO_DB_NAME", "driveDB"))

    storage_mode: str = Field(default_factory=lambda: os.getenv("STORAGE_MODE", "local"))
    local_storage_path: str = Field(default_factory=lambda: os.getenv("LOCAL_STORAGE_PATH", "storage"))

    minio_endpoint: str = Field(default_factory=lambda: os.getenv("MINIO_ENDPOINT", "minio:9000"))
    minio_access_key: str = Field(default_factory=lambda: os.getenv("MINIO_ACCESS_KEY", "admin"))
    minio_secret_key: str = Field(default_factory=lambda: os.getenv("MINIO_SECRET_KEY", "password"))
    minio_bucket: str = Field(default_factory=lambda: os.getenv("MINIO_BUCKET", "files"))
    use_minio: bool = Field(default_factory=lambda: os.getenv("USE_MINIO", "false").lower() == "true")


@lru_cache
def get_settings() -> Settings:
    return Settings()

