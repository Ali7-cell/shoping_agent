from pydantic import BaseModel, ConfigDict
from typing import Optional

class ProductResult(BaseModel):
    name: str
    price: int
    original_price: Optional[int] = None
    discount_percent: Optional[int] = None
    rating: Optional[float] = None
    reviews_count: Optional[int] = None
    product_url: str
    image_url: str
    source: str = "daraz"

    model_config = ConfigDict(from_attributes=True)
