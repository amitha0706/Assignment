from typing import Any
import logging

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from bson import ObjectId

from app.config import get_settings


_client: AsyncIOMotorClient | None = None
logger = logging.getLogger(__name__)


async def get_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        settings = get_settings()
        logger.info(f"Connecting to MongoDB at: {settings.mongo_uri[:20]}...")
        try:
            _client = AsyncIOMotorClient(settings.mongo_uri)
            # Test connection
            await _client.admin.command('ping')
            logger.info("MongoDB connection successful")
        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}", exc_info=True)
            raise
    return _client


async def get_database() -> AsyncIOMotorDatabase:
    client = await get_client()
    settings = get_settings()
    db = client[settings.mongo_db_name]
    logger.info(f"Using database: {settings.mongo_db_name}")
    try:
        await db["files"].create_index("upload_date", -1)
    except Exception as e:
        logger.warning(f"Index creation warning: {e}")
    return db


def to_object_id(id_str: str) -> ObjectId:
    return ObjectId(id_str)


def from_mongo(document: dict[str, Any]) -> dict[str, Any]:
    document["id"] = str(document.pop("_id"))
    return document

