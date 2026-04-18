import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Get the directory of current config file
BASE_DIR = Path(__file__).parent.resolve()

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=os.path.join(BASE_DIR, ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    GROQ_API_KEY: str = ""
    ELEVENLABS_API_KEY: str = ""
    ELEVENLABS_VOICE_ID: str = "pNInz6obpgDQGcFmaJgB"  # Default 'Adam' or similar
    SERP_API_KEY: str = ""
    MONGODB_URI: str = "mongodb://localhost:27017"
    DB_NAME: str = "shopping_agent"


# Singleton instance — import this everywhere
settings = Settings()
