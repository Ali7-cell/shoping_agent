import logging
import math
from backend.agent.state import AgentState

logger = logging.getLogger(__name__)

async def ranker_node(state: AgentState) -> AgentState:
    if state.get("final_response"):
        return state
        
    try:
        products = state.get("filtered_products", [])
        intent = state.get("intent", {})
        budget_max = intent.get("budget_max")
        brand = intent.get("brand")
        
        ranked = []
        for p in products:
            score = 0
            
            # Price fit score (0-30)
            if budget_max:
                if p.price <= budget_max:
                    ratio = p.price / budget_max
                    score += 30 * ratio
                else:
                    score += 0
            else:
                score += 15 
                
            # Rating score (0-30)
            if p.rating:
                score += (p.rating / 5.0) * 30
            else:
                score += 15
                
            # Review count score (0-20, log scale)
            if p.reviews_count and p.reviews_count > 0:
                val = math.log10(p.reviews_count + 1)
                normalized = min(val / 3.0, 1.0) 
                score += normalized * 20
                
            # Brand match (0-20)
            if brand and brand.lower() in p.name.lower():
                score += 20
                
            ranked.append((score, p))
            
        ranked.sort(key=lambda x: x[0], reverse=True)
        top_5 = [item[1] for item in ranked[:5]]
        
        state["ranked_products"] = top_5
        
    except Exception as e:
        logger.error(f"Error in ranker_node: {e}")
        state["ranked_products"] = []
        
    return state
