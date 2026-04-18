import logging
import asyncio
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
from backend.config import settings

logger = logging.getLogger(__name__)

# Global database connection
client: AsyncIOMotorClient = None
db = None

async def connect_to_mongo():
    """Initialize MongoDB connection on app startup."""
    global client, db
    try:
        if not settings.MONGODB_URI:
            logger.error("[DB FAIL] MONGODB_URI not configured")
            return

        client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=15000,
            connectTimeoutMS=15000,
            socketTimeoutMS=15000,
            tlsAllowInvalidCertificates=True,
            tlsAllowInvalidHostnames=True
        )
        db = client[settings.DB_NAME]

        # Test connection
        await asyncio.wait_for(client.admin.command("ping"), timeout=15.0)
        logger.info("[DB OK] Connected to MongoDB - Database: %s", settings.DB_NAME)

    except asyncio.TimeoutError:
        logger.error("[DB FAIL] MongoDB connection timeout after 15s")
        client = None
        db = None
    except Exception as e:
        logger.error("[DB FAIL] MongoDB connection error: %s", str(e)[:200])
        client = None
        db = None

async def close_mongo_connection():
    """Close MongoDB connection on app shutdown."""
    global client, db
    if client:
        client.close()
        client = None
        db = None
        logger.info("MongoDB connection closed")

async def save_message(session_id: str, role: str, content: str, products: list = None):
    """Save a chat message to the database."""
    if not db:
        logger.warning("Database not connected, skipping save")
        return

    try:
        doc = {
            "session_id": session_id,
            "role": role,
            "content": content,
            "products": products or [],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        await db.chat_history.insert_one(doc)
    except Exception as e:
        logger.error("Failed to save message: %s", e)

async def get_history(session_id: str, limit: int = 10):
    """Retrieve chat history for a session."""
    if not db:
        logger.warning("Database not connected, returning empty history")
        return []

    try:
        cursor = (
            db.chat_history
            .find({"session_id": session_id})
            .sort("_id", -1)
            .limit(limit)
        )
        docs = await cursor.to_list(length=limit)
        return docs[::-1]  # Reverse to chronological order
    except Exception as e:
        logger.error("Failed to get history: %s", e)
        return []