import asyncio
import logging
import re
import urllib.parse

from bs4 import BeautifulSoup
from playwright.async_api import (
    async_playwright,
    TimeoutError as PlaywrightTimeoutError,
)

from backend.tools.product_schema import ProductResult

logger = logging.getLogger(__name__)


class ScrapingException(Exception):
    pass


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_price(text: str) -> int | None:
    """Extract price from strings like 'Rs. 1,299' or 'PKR 12,340'."""
    if not text:
        return None
    
    # Priority 1: Match with prefix
    m = re.search(r"(?:Rs\.?|PKR)\s*([\d,]+)", text, re.IGNORECASE)
    if m:
        try:
            return int(m.group(1).replace(",", ""))
        except ValueError:
            pass
            
    # Priority 2: Match standalone large number (>= 100) that looks like a price
    # We avoid small numbers often found in titles (e.g., "Pack of 2", "12XL")
    matches = re.findall(r"([\d,]{3,})", text)
    for match in matches:
        val_str = match.replace(",", "")
        if val_str.isdigit():
            val = int(val_str)
            if val >= 50: # Assume prices start around 50 PKR
                return val
                
    return None


# Ordered list of CSS selectors Daraz has used over time.
# We try each and use whichever matches first.
_PRODUCT_SELECTORS = [
    "[data-qa-locator='product-item']",
    "div.gridItem--Yd0sa",
    "div[data-item-id]",
    ".ant-card",
]

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


# ---------------------------------------------------------------------------
# Core scraper
# ---------------------------------------------------------------------------

async def _fetch_html(url: str, retries: int = 2) -> str:
    """Launch headless Chromium, navigate to *url* and return page HTML."""
    last_error: Exception | None = None

    for attempt in range(retries + 1):
        try:
            async with async_playwright() as pw:
                browser = await pw.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=_USER_AGENT,
                    viewport={"width": 1920, "height": 1080},
                    locale="en-PK",
                )
                page = await context.new_page()

                await page.goto(url, wait_until="domcontentloaded", timeout=30_000)

                # Try each known selector; settle on the first hit.
                loaded = False
                for selector in _PRODUCT_SELECTORS:
                    try:
                        await page.wait_for_selector(selector, timeout=8_000)
                        loaded = True
                        logger.info(
                            "Daraz page loaded (attempt %d) via selector %s",
                            attempt + 1,
                            selector,
                        )
                        break
                    except PlaywrightTimeoutError:
                        continue

                if not loaded:
                    # Last-resort: scroll a bit and wait for any products to render
                    await page.evaluate("window.scrollTo(0, 600)")
                    await page.wait_for_timeout(3_000)
                    logger.warning(
                        "No known product selector found (attempt %d); "
                        "parsing whatever the page has.",
                        attempt + 1,
                    )

                html = await page.content()
                await browser.close()
                return html

        except PlaywrightTimeoutError as exc:
            last_error = exc
            logger.warning("Playwright timeout (attempt %d): %s", attempt + 1, exc)
        except Exception as exc:
            last_error = exc
            logger.warning("Playwright error (attempt %d): %s", attempt + 1, exc)

    raise ScrapingException(
        f"Failed to load Daraz after {retries + 1} attempts: {last_error}"
    )


def _parse_products(html: str) -> list[dict]:
    """Parse raw product dicts from Daraz catalogue HTML."""
    soup = BeautifulSoup(html, "html.parser")

    # Find product containers using every known selector
    product_divs = []
    for selector in _PRODUCT_SELECTORS:
        product_divs = soup.select(selector)
        if product_divs:
            break

    if not product_divs:
        logger.warning("No product containers found in HTML")
        return []

    products: list[dict] = []

    for div in product_divs:
        try:
            # ---- Product URL & Name ----
            a_tags = div.find_all("a", href=True)
            if not a_tags:
                continue

            main_link = None
            for a in a_tags:
                href = a["href"]
                if any(kw in href for kw in ("products", "-i", "item", "catalog")):
                    main_link = a
                    break
            if main_link is None:
                main_link = a_tags[0]

            product_url = main_link["href"]
            if product_url.startswith("//"):
                product_url = "https:" + product_url
            elif product_url.startswith("/"):
                product_url = "https://www.daraz.pk" + product_url

            # ---- Image ----
            img = div.find("img")
            image_url = ""
            if img:
                image_url = img.get("src") or img.get("data-src") or ""
                if image_url.startswith("//"):
                    image_url = "https:" + image_url

            # Try multiple strategies to get product name
            name = main_link.get("title", "").strip()
            if not name:
                title_div = div.find("div", class_=re.compile(r"title", re.I))
                if title_div:
                    name = title_div.get_text(strip=True)
            if not name:
                # Try any element with 'name' in its class
                name_el = div.find(attrs={"class": re.compile(r"name|title", re.I)})
                if name_el:
                    name = name_el.get_text(strip=True)
            if not name:
                name = main_link.get_text(strip=True)
            if not name and img:
                name = img.get("alt", "").strip()
            if not name:
                name = "Unknown Product"

            # ---- Prices ----
            text_block = div.get_text(separator=" ")
            
            # Use the helper for more robust parsing
            price = _parse_price(text_block)
            if not price:
                continue # Skip if no price found
                
            # Attempt to find original price (strikethrough)
            original_price = None
            price_matches = re.findall(r"Rs\.?\s*([\d,]+)", text_block)
            if len(price_matches) > 1:
                p2 = int(price_matches[1].replace(",", ""))
                if p2 > price:
                    original_price = p2

            # ---- Discount ----
            discount_percent = None
            dm = re.search(r"(\d+)\s*%\s*(?:Off|-)", text_block, re.IGNORECASE)
            if dm:
                discount_percent = int(dm.group(1))

            # ---- Rating & Reviews ----
            rating = None
            reviews_count = None
            
            # Common pattern: "4.5 / 5 (123)"
            rating_match = re.search(r"(\d+\.?\d*)\s*/\s*5", text_block)
            if rating_match:
                rating = float(rating_match.group(1))
            
            review_match = re.search(r"\((\d+)\)", text_block)
            if review_match:
                reviews_count = int(review_match.group(1))
                if rating is None:
                    rating = 4.0 # Reasonable fallback if reviews exist

            products.append(
                {
                    "name": name[:200],
                    "price": price,
                    "original_price": original_price,
                    "discount_percent": discount_percent,
                    "rating": rating,
                    "reviews_count": reviews_count,
                    "product_url": product_url[:500],
                    "image_url": image_url[:300],
                    "source": "daraz",
                }
            )

        except Exception as exc:
            logger.debug("Failed to parse a product div: %s", exc)
            continue

    return products


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def scrape_daraz(
    query: str,
    max_price: int | None = None,
    min_price: int | None = None,
    limit: int = 10,
) -> list[ProductResult]:
    """
    Scrape Daraz.pk for *query*, optionally filtering by price range.

    Returns at most *limit* ``ProductResult`` objects.
    On any unrecoverable failure returns an empty list (never crashes the agent).
    """
    encoded = urllib.parse.quote_plus(query)
    url = f"https://www.daraz.pk/catalog/?q={encoded}"

    try:
        html = await _fetch_html(url)
    except ScrapingException as exc:
        logger.error("Daraz scraping failed for '%s': %s", query, exc)
        return []

    raw = _parse_products(html)

    if not raw:
        logger.warning("No products parsed from Daraz for '%s'", query)
        return []

    # Apply price filters
    filtered: list[ProductResult] = []
    for item in raw:
        if max_price is not None and item["price"] > max_price:
            continue
        if min_price is not None and item["price"] < min_price:
            continue
        try:
            filtered.append(ProductResult(**item))
        except Exception as exc:
            logger.debug("ProductResult validation failed: %s", exc)
            continue
        if len(filtered) >= limit:
            break

    logger.info(
        "Daraz scraper returned %d products for '%s' (raw=%d)",
        len(filtered),
        query,
        len(raw),
    )
    return filtered
