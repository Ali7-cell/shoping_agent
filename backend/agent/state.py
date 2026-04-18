from typing import TypedDict, Optional, Any
from backend.tools.product_schema import ProductResult

class AgentState(TypedDict):
    query: str
    session_id: str
    intent: dict # category, budget_min, budget_max, brand, keywords, language
    tool_choice: str
    raw_products: list[ProductResult]
    filtered_products: list[ProductResult]
    ranked_products: list[ProductResult]
    final_response: str
    chat_history: list[Any]
