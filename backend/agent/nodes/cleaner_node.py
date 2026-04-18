import logging
from backend.agent.state import AgentState

logger = logging.getLogger(__name__)

async def cleaner_node(state: AgentState) -> AgentState:
    if state.get("final_response"):
        return state
        
    try:
        raw_products = state.get("raw_products", [])
        
        # Remove empty
        clean_products = [p for p in raw_products if p.name and p.price]
        
        # Remove duplicates
        seen_urls = set()
        unique_products = []
        for p in clean_products:
            if p.product_url not in seen_urls:
                seen_urls.add(p.product_url)
                unique_products.append(p)
                
        state["filtered_products"] = unique_products
        
    except Exception as e:
        logger.error(f"Error in cleaner_node: {e}")
        state["filtered_products"] = []
        
    return state
