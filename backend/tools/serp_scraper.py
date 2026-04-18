import logging
from serpapi import GoogleSearch
from backend.config import settings
from backend.tools.product_schema import ProductResult

logger = logging.getLogger(__name__)

async def scrape_serp(query: str, limit: int = 10) -> list[ProductResult]:
    """
    Search for products using SerpAPI (Google Shopping).
    """
    api_key = settings.SERP_API_KEY
    if not api_key:
        logger.warning("SERP_API_KEY not found, skipping SerpAPI search.")
        return []

    try:
        params = {
            "engine": "google_shopping",
            "q": query,
            "api_key": api_key,
            "hl": "en",
            "gl": "pk"  # Pakistan for relevant currency and stores
        }

        search = GoogleSearch(params)
        results = search.get_dict()
        
        shopping_results = results.get("shopping_results", [])
        products = []

        for item in shopping_results[:limit]:
            try:
                # Extract price as integer
                price_str = item.get("price", "0")
                # Remove currency symbols and commas
                price_numeric = "".join(filter(str.isdigit, price_str))
                price = int(price_numeric) if price_numeric else 0
                
                products.append(ProductResult(
                    name=item.get("title", "Unknown Product"),
                    price=price,
                    original_price=None,
                    discount_percent=None,
                    rating=item.get("rating"),
                    reviews_count=item.get("reviews"),
                    product_url=item.get("link", ""),
                    image_url=item.get("thumbnail", ""),
                    source="google_shopping"
                ))
            except Exception as e:
                logger.debug(f"Failed to parse SerpAPI item: {e}")
                continue

        return products

    except Exception as e:
        logger.error(f"Error searching SerpAPI: {e}")
        return []
