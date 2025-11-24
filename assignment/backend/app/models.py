from datetime import datetime
from typing import Optional


class FileMetadata:
    def __init__(
        self,
        *,
        id: str,
        filename: str,
        original_filename: str,
        size: int,
        file_type: str,
        upload_date: datetime,
        storage_path: str,
        download_url: Optional[str] = None,
    ) -> None:
        self.id = id
        self.filename = filename
        self.original_filename = original_filename
        self.size = size
        self.file_type = file_type
        self.upload_date = upload_date
        self.storage_path = storage_path
        self.download_url = download_url

