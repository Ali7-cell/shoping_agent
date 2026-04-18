from pydantic import BaseModel, Field
from typing import List, Optional
import datetime

class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100, description="Session identifier")
    message: str = Field(..., min_length=1)

class ProductResponse(BaseModel):
    name: str
    price: int
    original_price: Optional[int] = None
    discount_percent: Optional[int] = None
    rating: Optional[float] = None
    reviews_count: Optional[int] = None
    product_url: str
    image_url: str
    source: str

class ChatResponse(BaseModel):
    session_id: str
    response: str
    products: List[ProductResponse]
    timestamp: str