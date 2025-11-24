from datetime import datetime, timezone
from typing import Any, BinaryIO
import logging

from fastapi import HTTPException, status
from fastapi.responses import StreamingResponse
from bson import ObjectId

from app.schemas import FileCreateResponse, FileItem
from app.services.db_service import get_database, from_mongo
from app.services.storage_service import StorageService


logger = logging.getLogger(__name__)


async def upload_file(*, filename: str, content_type: str, size: int, file_obj: BinaryIO) -> FileCreateResponse:
    try:
        logger.info(f"Starting file upload: {filename}, size: {size}")
        db = await get_database()
        collection = db["files"]

        doc: dict[str, Any] = {
            "filename": filename,
            "original_filename": filename,
            "size": size,
            "file_type": content_type,
            "upload_date": datetime.now(timezone.utc),
            "storage_path": "",
            "download_url": None,
        }
        logger.info("Inserting document to MongoDB")
        result = await collection.insert_one(doc)
        file_id = str(result.inserted_id)
        logger.info(f"MongoDB insert successful, file_id: {file_id}")

        logger.info("Saving file to storage")
        storage = StorageService()
        storage_path = await storage.save(file_id, file_obj, content_type)
        logger.info(f"Storage save successful, path: {storage_path}")

        await collection.update_one({"_id": ObjectId(file_id)}, {"$set": {"storage_path": storage_path}})
        doc["_id"] = ObjectId(file_id)
        doc["storage_path"] = storage_path
        data = from_mongo(doc)
        return FileCreateResponse(**data)
    except Exception as e:
        logger.error(f"Upload file error: {e}", exc_info=True)
        raise


async def list_files() -> list[FileItem]:
    db = await get_database()
    cursor = db["files"].find().sort("upload_date", -1)
    files: list[FileItem] = []
    async for doc in cursor:
        data = from_mongo(doc)
        files.append(FileItem(**data))
    return files


async def rename_file(file_id: str, new_name: str) -> FileItem:
    db = await get_database()
    collection = db["files"]
    from bson import ObjectId

    result = await collection.find_one_and_update(
        {"_id": ObjectId(file_id)},
        {"$set": {"filename": new_name}},
        return_document=True,
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    data = from_mongo(result)
    return FileItem(**data)


async def delete_file(file_id: str) -> None:
    db = await get_database()
    collection = db["files"]
    from bson import ObjectId

    doc = await collection.find_one({"_id": ObjectId(file_id)})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    storage_path = doc.get("storage_path")

    storage = StorageService()
    if storage_path:
        await storage.delete(storage_path)

    await collection.delete_one({"_id": ObjectId(file_id)})


async def download_file(file_id: str) -> StreamingResponse:
    db = await get_database()
    collection = db["files"]
    from bson import ObjectId

    doc = await collection.find_one({"_id": ObjectId(file_id)})
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    storage_path = doc.get("storage_path")
    if not storage_path:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="File storage path missing")

    storage = StorageService()
    file_like = await storage.open(storage_path)

    def iterfile() -> Any:
        with file_like as f:
            while True:
                chunk = f.read(1024 * 1024)
                if not chunk:
                    break
                yield chunk

    return StreamingResponse(iterfile(), media_type=doc.get("file_type") or "application/octet-stream", headers={"Content-Disposition": f"attachment; filename={doc.get('filename')}"})

