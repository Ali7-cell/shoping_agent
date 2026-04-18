import os
import re
import logging
import httpx
from backend.config import settings

logger = logging.getLogger(__name__)

async def text_to_speech(text: str) -> bytes:
    if len(text) > 4096:
        truncated = text[:4096]
        last_punct = max(truncated.rfind('.'), truncated.rfind('?'), truncated.rfind('!'))
        if last_punct != -1:
            text = text[:last_punct+1]
        else:
            text = text[:4096]
            
    api_key = settings.ELEVENLABS_API_KEY
    voice_id = settings.ELEVENLABS_VOICE_ID
    
    if not api_key:
        logger.error("ELEVENLABS_API_KEY not found")
        raise ValueError("TTS service is not configured (missing ElevenLabs API Key)")

    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": api_key
        }
        
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data, headers=headers, timeout=30.0)
            
            if response.status_code != 200:
                logger.error(f"ElevenLabs error: {response.text}")
                raise Exception(f"ElevenLabs API returned status code {response.status_code}")
                
            return response.content
            
    except Exception as e:
        logger.error(f"Error in ElevenLabs text to speech: {e}")
        raise
