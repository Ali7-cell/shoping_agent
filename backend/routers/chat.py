from fastapi import APIRouter, HTTPException
from backend.models import ChatRequest, ChatResponse
import datetime

from backend.agent.graph import run_agent
from backend.database import get_history, save_message

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):

    try:
        last_messages = await get_history(request.session_id, limit=10)
        chat_history = [{"role": msg["role"], "content": msg["content"]} for msg in last_messages]

        await save_message(request.session_id, role="user", content=request.message)

        result = await run_agent(query=request.message, session_id=request.session_id, chat_history=chat_history)

        response_text = result["response"]
        products = result["products"]

        await save_message(request.session_id, role="assistant", content=response_text, products=products)

        return ChatResponse(
            session_id=request.session_id,
            response=response_text,
            products=products,
            timestamp=datetime.datetime.now().isoformat()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    try:
        history = await get_history(session_id, limit=20)
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
