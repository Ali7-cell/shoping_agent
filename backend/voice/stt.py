import os
import io
from groq import AsyncGroq
import logging

from backend.config import settings

logger = logging.getLogger(__name__)

async def transcribe_audio(audio_bytes: bytes, filename: str) -> str:
    if len(audio_bytes) < 4000: # approximation for 0.5s of audio
        raise ValueError("Audio length too short (less than 0.5 seconds)")
        
    api_key = settings.GROQ_API_KEY
    if not api_key:
        logger.error("GROQ_API_KEY not found in settings")
        raise ValueError("STT service is not configured (missing Groq API Key)")

    client = AsyncGroq(api_key=api_key)
    try:
        # Groq expects a tuple for the file: (filename, bytes) or a file-like object
        language = None
        if "urdu" in filename.lower() or "ur" in filename.lower():
            language = "ur"
            
        response = await client.audio.transcriptions.create(
            model="whisper-large-v3",
            file=(filename, audio_bytes),
            language=language
        )
        return response.text
    except Exception as e:
        logger.error(f"Error in Groq speech to text: {e}")
        raise
