import os
from pathlib import Path
from typing import BinaryIO, Optional
import logging

from minio import Minio

from app.config import get_settings


logger = logging.getLogger(__name__)


class StorageService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.mode = self.settings.storage_mode
        self.base_path = Path(self.settings.local_storage_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

        self._minio_client: Optional[Minio] = None
        if self.settings.use_minio or self.mode == "minio":
            endpoint = self.settings.minio_endpoint
            if ":" not in endpoint:
                endpoint = f"{endpoint}"
            self._minio_client = Minio(
                endpoint,
                access_key=self.settings.minio_access_key,
                secret_key=self.settings.minio_secret_key,
                secure=False,
            )
            if not self._minio_client.bucket_exists(self.settings.minio_bucket):
                self._minio_client.make_bucket(self.settings.minio_bucket)

    async def save(self, file_id: str, file_obj: BinaryIO, content_type: str) -> str:
        try:
            if self.mode == "minio" and self._minio_client is not None:
                logger.info(f"Saving to MinIO: {file_id}")
                self._minio_client.put_object(
                    self.settings.minio_bucket,
                    file_id,
                    file_obj,
                    length=-1,
                    part_size=10 * 1024 * 1024,
                    content_type=content_type,
                )
                return file_id
            logger.info(f"Saving to local storage: {file_id}")
            path = self.base_path / file_id
            logger.info(f"Storage path: {path}")
            with open(path, "wb") as out:
                while True:
                    chunk = file_obj.read(1024 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
            logger.info(f"File saved successfully to {path}")
            return str(path)
        except Exception as e:
            logger.error(f"Storage save error: {e}", exc_info=True)
            raise

    async def delete(self, storage_path: str) -> None:
        if self.mode == "minio" and self._minio_client is not None:
            self._minio_client.remove_object(self.settings.minio_bucket, storage_path)
            return
        path = Path(storage_path)
        if path.exists():
            path.unlink()

    async def open(self, storage_path: str) -> BinaryIO:
        if self.mode == "minio" and self._minio_client is not None:
            response = self._minio_client.get_object(self.settings.minio_bucket, storage_path)
            return response  # type: ignore[return-value]
        return open(storage_path, "rb")

