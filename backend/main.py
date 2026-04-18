import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager
from backend.routers.chat import router as chat_router
from backend.routers.voice import router as voice_router
from backend.database import connect_to_mongo, close_mongo_connection, db
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app lifecycle: startup and shutdown."""
    logger.info("🚀 Starting Shopping Agent API...")
    await connect_to_mongo()
    yield
    logger.info("🛑 Shutting down Shopping Agent API...")
    await close_mongo_connection()

app = FastAPI(
    title="Shopping Agent API",
    lifespan=lifespan,
    description="AI-powered shopping assistant with chat and voice capabilities"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(voice_router)

@app.get("/health")
async def health_check():
    """Health check endpoint - returns server and database status."""
    return {
        "status": "ok",
        "database": "connected" if db else "disconnected",
        "app": "Shopping Agent API",
        "version": "1.0.0"
    }
