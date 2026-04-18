import os
import json
import logging
from backend.agent.state import AgentState
from groq import AsyncGroq
from backend.config import settings

logger = logging.getLogger(__name__)

async def intent_node(state: AgentState) -> AgentState:
    api_key = settings.GROQ_API_KEY
    if not api_key:
        logger.error("GROQ_API_KEY not found")
        # Fallback to default intent
        state["intent"] = {
            "category": "general",
            "budget_max": None,
            "budget_min": None,
            "brand": None,
            "keywords": [state["query"]],
            "language": "mixed"
        }
        return state

    try:
        client = AsyncGroq(api_key=api_key)
        
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "extract_intent",
                    "description": "Extracts the user's intent for shopping.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "category": {
                                "type": ["string", "null"],
                                "description": "The category of the product, e.g., 'phones', 'laptops', 'headphones'."
                            },
                            "budget_max": {
                                "type": ["integer", "null"],
                                "description": "The maximum budget specified by the user in PKR."
                            },
                            "budget_min": {
                                "type": ["integer", "null"],
                                "description": "The minimum budget specified by the user in PKR."
                            },
                            "brand": {
                                "type": ["string", "null"],
                                "description": "The brand specified by the user."
                            },
                            "keywords": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                },
                                "description": "Important keywords from the query."
                            },
                            "language": {
                                "type": "string",
                                "enum": ["urdu", "english", "mixed"],
                                "description": "The language of the user's query."
                            }
                        },
                        "required": ["category", "budget_max", "budget_min", "brand", "keywords", "language"]
                    }
                }
            }
        ]
        
        chat_history_messages = []
        for msg in state.get("chat_history", []):
            chat_history_messages.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})
            
        messages = chat_history_messages + [{"role": "user", "content": state["query"]}]
        
        completion = await client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=tools,
            tool_choice={"type": "function", "function": {"name": "extract_intent"}}
        )
        
        response_message = completion.choices[0].message
        if response_message.tool_calls:
            args = response_message.tool_calls[0].function.arguments
            intent = json.loads(args)
            state["intent"] = intent
        else:
            # Fallback if no tool call
            state["intent"] = {
                "category": "general",
                "budget_max": None,
                "budget_min": None,
                "brand": None,
                "keywords": [state["query"]],
                "language": "mixed"
            }
        
    except Exception as e:
        logger.error(f"Error in Groq intent_node: {e}")
        state["intent"] = {
            "category": "general",
            "budget_max": None,
            "budget_min": None,
            "brand": None,
            "keywords": [state["query"]],
            "language": "mixed"
        }
        
    return state
