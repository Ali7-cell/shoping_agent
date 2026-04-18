from langgraph.graph import StateGraph, START, END
from backend.agent.state import AgentState
from backend.agent.nodes.intent_node import intent_node
from backend.agent.nodes.tool_selector import tool_selector
from backend.agent.nodes.fetcher_node import fetcher_node
from backend.agent.nodes.cleaner_node import cleaner_node
from backend.agent.nodes.ranker_node import ranker_node
from backend.agent.nodes.responder_node import responder_node
from backend.utils import price_extractor

def build_graph():
    builder = StateGraph(AgentState)
    
    builder.add_node("intent", intent_node)
    builder.add_node("tool_select", tool_selector)
    builder.add_node("fetch", fetcher_node)
    builder.add_node("clean", cleaner_node)
    builder.add_node("rank", ranker_node)
    builder.add_node("respond", responder_node)
    
    builder.add_edge(START, "intent")
    builder.add_edge("intent", "tool_select")
    builder.add_edge("tool_select", "fetch")
    builder.add_edge("fetch", "clean")
    builder.add_edge("clean", "rank")
    builder.add_edge("rank", "respond")
    builder.add_edge("respond", END)
    
    return builder.compile()

shopping_graph = build_graph()

async def run_agent(query: str, session_id: str, chat_history: list = None) -> dict:
    if chat_history is None:
        chat_history = []
        
    initial_state = {
        "query": query,
        "session_id": session_id,
        "chat_history": chat_history,
        "intent": {},
        "tool_choice": "",
        "raw_products": [],
        "filtered_products": [],
        "ranked_products": [],
        "final_response": ""
    }
    
    # Run the graph
    result = await shopping_graph.ainvoke(initial_state)
    
    return {
        "response": result.get("final_response"),
        "products": [p.model_dump() for p in result.get("ranked_products", [])]
    }
