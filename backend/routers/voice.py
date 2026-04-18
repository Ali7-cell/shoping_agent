from fastapi import APIRouter, HTTPException, UploadFile, Form, File
import base64

from backend.voice.stt import transcribe_audio
from backend.voice.tts import text_to_speech
from backend.agent.graph import run_agent
from backend.database import get_history, save_message

router = APIRouter(prefix="/voice", tags=["Voice"])

@router.post("/")
async def voice_endpoint(
    audio: UploadFile = File(...),
    session_id: str = Form(...)
):
        
    try:
        audio_bytes = await audio.read()
        
        try:
            transcript = await transcribe_audio(audio_bytes, audio.filename)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
            
        last_messages = await get_history(session_id, limit=10)
        chat_history = [{"role": msg["role"], "content": msg["content"]} for msg in last_messages]
        
        await save_message(session_id, role="user", content=transcript)
        
        result = await run_agent(query=transcript, session_id=session_id, chat_history=chat_history)
        
        response_text = result["response"]
        products = result["products"]
        
        tts_audio_bytes = await text_to_speech(response_text)
        audio_base64 = base64.b64encode(tts_audio_bytes).decode('utf-8')
        
        await save_message(session_id, role="assistant", content=response_text, products=products)
        
        return {
            "transcript": transcript,
            "response": response_text,
            "products": products,
            "audio_base64": audio_base64
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
