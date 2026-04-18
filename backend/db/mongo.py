import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from backend.config import settings

logger = logging.getLogger(__name__)

# Module-level singleton holder
_client: AsyncIOMotorClient | None = None
_database: AsyncIOMotorDatabase | None = None


async def connect_to_mongo() -> None:
    """Create and store a Motor client singleton. Call on app startup."""
    global _client, _database
    try:
        _client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=5000,
        )
        _database = _client[settings.DB_NAME]
        # Ping to verify connection
        await _client.admin.command("ping")
        logger.info("✅ Connected to MongoDB: %s / %s", settings.MONGODB_URI, settings.DB_NAME)
    except Exception as exc:
        logger.error("❌ MongoDB connection failed: %s", exc)
        raise


async def close_mongo_connection() -> None:
    """Close the Motor client. Call on app shutdown."""
    global _client, _database
    if _client is not None:
        _client.close()
        _client = None
        _database = None
        logger.info("🔌 MongoDB connection closed.")


def get_database() -> AsyncIOMotorDatabase:
    """Return the active database instance. Raises if not yet connected."""
    if _database is None:
        raise RuntimeError(
            "Database is not connected. Ensure connect_to_mongo() was called on startup."
        )
    return _database
