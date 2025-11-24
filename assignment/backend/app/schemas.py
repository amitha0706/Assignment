from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class FileCreateResponse(BaseModel):
    id: str = Field(..., description="Unique ID of uploaded file")
    filename: str
    original_filename: str
    size: int
    file_type: str
    upload_date: datetime
    storage_path: str
    download_url: Optional[str] = None


class FileItem(BaseModel):
    id: str
    filename: str
    original_filename: str
    size: int
    file_type: str
    upload_date: datetime
    storage_path: str
    download_url: Optional[str] = None


class FileListResponse(BaseModel):
    files: list[FileItem]


class RenameRequest(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)


class MessageResponse(BaseModel):
    message: str

