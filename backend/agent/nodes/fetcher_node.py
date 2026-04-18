import logging
import asyncio
from backend.agent.state import AgentState
from backend.scraper import DarazScraper

logger = logging.getLogger(__name__)

async def fetcher_node(state: AgentState) -> AgentState:
    if state.get("final_response"):
        return state

    try:
        intent = state.get("intent", {})
        keywords = " ".join(intent.get("keywords") or [])

        search_query = keywords or state.get("query", "products")
        max_price = intent.get("budget_max")

        logger.info(f"Fetching products from Daraz for query: {search_query}")

        scraper = DarazScraper()
        products = await scraper.scrape(search_query, max_price=max_price)

        state["raw_products"] = products

    except Exception as e:
        logger.error(f"Error in fetcher_node: {e}")
        state["raw_products"] = []
        state["final_response"] = "Sorry, I encountered an issue while searching for products."

    return state
