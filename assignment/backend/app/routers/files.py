from fastapi import APIRouter, UploadFile, File, HTTPException, status
import logging

from app.schemas import FileListResponse, FileCreateResponse, RenameRequest, MessageResponse, FileItem
from app.services import file_service


router = APIRouter(prefix="/files", tags=["files"])
logger = logging.getLogger(__name__)


@router.post("/upload", response_model=FileCreateResponse)
async def upload(file: UploadFile = File(...)):
    try:
        logger.info(f"Upload request received for file: {file.filename}")
        content = await file.read()
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file")
        from io import BytesIO

        size = len(content)
        buffer = BytesIO(content)
        logger.info(f"File size: {size} bytes, content_type: {file.content_type}")
        result = await file_service.upload_file(
            filename=file.filename,
            content_type=file.content_type or "application/octet-stream",
            size=size,
            file_obj=buffer,
        )
        logger.info(f"Upload successful: {result.id}")
        return result
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise


@router.get("", response_model=FileListResponse)
async def list_files():
    files = await file_service.list_files()
    return FileListResponse(files=files)


@router.put("/{file_id}/rename", response_model=FileItem)
async def rename(file_id: str, body: RenameRequest):
    return await file_service.rename_file(file_id, body.filename)


@router.delete("/{file_id}", response_model=MessageResponse)
async def delete(file_id: str):
    await file_service.delete_file(file_id)
    return MessageResponse(message="Deleted")


@router.get("/{file_id}/download")
async def download(file_id: str):
    return await file_service.download_file(file_id)

