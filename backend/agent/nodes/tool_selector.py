from backend.agent.state import AgentState

async def tool_selector(state: AgentState) -> AgentState:
    if state.get("final_response"):
        return state
    state["tool_choice"] = "scrape"
    return state
