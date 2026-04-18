import os
import logging
from backend.agent.state import AgentState
from groq import AsyncGroq
from backend.config import settings

logger = logging.getLogger(__name__)

async def responder_node(state: AgentState) -> AgentState:
    if state.get("final_response"):
        return state
        
    api_key = settings.GROQ_API_KEY
    if not api_key:
        logger.error("GROQ_API_KEY not found")
        state["final_response"] = "I found some products but my communication service is currently unavailable. Please see the list below!"
        return state

    try:
        client = AsyncGroq(api_key=api_key)
        
        intent = state.get("intent", {})
        language = intent.get("language", "mixed")
        products = state.get("ranked_products", [])
        
        if not products:
            state["final_response"] = "I couldn't find any products matching your criteria."
            if language in ["urdu", "mixed"]:
                state["final_response"] = "Mujhe aapki criteria ke mutabiq koi products nahi mili, kindly specify another criteria."
            return state
            
        top_products = products[:2]
        product_summaries = []
        for i, p in enumerate(top_products):
            product_summaries.append(f"{i+1}. {p.name} for Rs. {p.price}")
            
        products_text = "\n".join(product_summaries)
        
        system_prompt = f"You are a helpful shopping assistant. The user wants to buy something. " \
                        f"You have found these top products:\n{products_text}\n" \
                        f"Respond to the user naturally mentioning one or two products. Keep the response concise." 
                        
        if language in ["urdu", "mixed"]:
            system_prompt += " Respond in Roman Urdu naturally like a local Pakistani friend would."
        else:
            system_prompt += " Respond in English naturally and friendly."
            
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": state["query"]}
        ]
        
        response = await client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )
        
        state["final_response"] = response.choices[0].message.content
        
    except Exception as e:
        logger.error(f"Error in Groq responder_node: {e}")
        state["final_response"] = "I found some products but couldn't generate a personalized message. Check out the list below!"
        
    return state
